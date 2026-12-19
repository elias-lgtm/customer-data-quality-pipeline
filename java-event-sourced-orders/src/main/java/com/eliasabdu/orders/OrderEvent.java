package com.eliasabdu.orders;

import jakarta.persistence.*;
import java.time.Instant;

@Entity
@Table(
    name = "order_events",
    uniqueConstraints = @UniqueConstraint(
        name = "uq_order_version",
        columnNames = {"order_id", "event_version"}
    ),
    indexes = @Index(name = "idx_order_event_stream", columnList = "order_id,event_version")
)
public class OrderEvent {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "order_id", nullable = false, length = 36)
    private String orderId;

    @Column(name = "event_version", nullable = false)
    private long version;

    @Column(name = "event_type", nullable = false, length = 40)
    private String eventType;

    @Column(nullable = false, length = 1000)
    private String payload;

    @Column(nullable = false)
    private Instant occurredAt;

    protected OrderEvent() {}

    public OrderEvent(String orderId, long version, String eventType, String payload) {
        this.orderId = orderId;
        this.version = version;
        this.eventType = eventType;
        this.payload = payload;
        this.occurredAt = Instant.now();
    }

    public Long getId() { return id; }
    public String getOrderId() { return orderId; }
    public long getVersion() { return version; }
    public String getEventType() { return eventType; }
    public String getPayload() { return payload; }
    public Instant getOccurredAt() { return occurredAt; }
}
