package com.eliasabdu.orders;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;
import java.util.UUID;

@Service
public class OrderService {
    private final OrderEventRepository events;

    public OrderService(OrderEventRepository events) {
        this.events = events;
    }

    public record OrderView(String orderId, String status, BigDecimal amount, long version) {}

    @Transactional
    public OrderView create(BigDecimal amount) {
        BigDecimal safeAmount = money(amount);
        if (safeAmount.signum() <= 0) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Order amount must be positive.");
        }
        String id = UUID.randomUUID().toString();
        events.save(new OrderEvent(id, 1, "ORDER_CREATED", safeAmount.toPlainString()));
        return get(id);
    }

    @Transactional
    public OrderView transition(String id, String eventType) {
        OrderView current = get(id);
        boolean allowed = switch (eventType) {
            case "PAYMENT_CAPTURED" -> current.status().equals("PENDING_PAYMENT");
            case "ORDER_SHIPPED" -> current.status().equals("PAID");
            case "ORDER_CANCELLED" -> current.status().equals("PENDING_PAYMENT");
            default -> false;
        };
        if (!allowed) {
            throw new ResponseStatusException(
                HttpStatus.CONFLICT,
                "Invalid order transition from " + current.status() + " using " + eventType
            );
        }
        events.save(new OrderEvent(id, current.version() + 1, eventType, "{}"));
        return get(id);
    }

    @Transactional(readOnly = true)
    public OrderView get(String id) {
        List<OrderEvent> stream = events.findByOrderIdOrderByVersionAsc(id);
        if (stream.isEmpty()) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Order not found.");
        }

        String status = "UNKNOWN";
        BigDecimal amount = BigDecimal.ZERO;
        long version = 0;
        for (OrderEvent event : stream) {
            version = event.getVersion();
            switch (event.getEventType()) {
                case "ORDER_CREATED" -> {
                    status = "PENDING_PAYMENT";
                    amount = new BigDecimal(event.getPayload());
                }
                case "PAYMENT_CAPTURED" -> status = "PAID";
                case "ORDER_SHIPPED" -> status = "SHIPPED";
                case "ORDER_CANCELLED" -> status = "CANCELLED";
                default -> throw new IllegalStateException("Unknown event type: " + event.getEventType());
            }
        }
        return new OrderView(id, status, amount, version);
    }

    @Transactional(readOnly = true)
    public List<OrderEvent> history(String id) {
        if (!events.existsByOrderId(id)) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Order not found.");
        }
        return events.findByOrderIdOrderByVersionAsc(id);
    }

    private BigDecimal money(BigDecimal amount) {
        return amount.setScale(2, RoundingMode.HALF_UP);
    }
}
