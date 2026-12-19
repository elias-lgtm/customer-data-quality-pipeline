package com.eliasabdu.orders;

import jakarta.validation.Valid;
import jakarta.validation.constraints.DecimalMin;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.util.List;

@RestController
@RequestMapping("/api/orders")
public class OrderController {
    private final OrderService service;

    public OrderController(OrderService service) {
        this.service = service;
    }

    public record CreateOrderRequest(
        @DecimalMin(value = "0.01", message = "Amount must be positive.") BigDecimal amount
    ) {}

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public OrderService.OrderView create(@Valid @RequestBody CreateOrderRequest request) {
        return service.create(request.amount());
    }

    @GetMapping("/{orderId}")
    public OrderService.OrderView get(@PathVariable String orderId) {
        return service.get(orderId);
    }

    @GetMapping("/{orderId}/events")
    public List<OrderEvent> history(@PathVariable String orderId) {
        return service.history(orderId);
    }

    @PostMapping("/{orderId}/capture-payment")
    public OrderService.OrderView capturePayment(@PathVariable String orderId) {
        return service.transition(orderId, "PAYMENT_CAPTURED");
    }

    @PostMapping("/{orderId}/ship")
    public OrderService.OrderView ship(@PathVariable String orderId) {
        return service.transition(orderId, "ORDER_SHIPPED");
    }

    @PostMapping("/{orderId}/cancel")
    public OrderService.OrderView cancel(@PathVariable String orderId) {
        return service.transition(orderId, "ORDER_CANCELLED");
    }
}
