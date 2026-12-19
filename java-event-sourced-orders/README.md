# Event-Sourced Order Fulfillment Engine

A Java 21 and Spring Boot API that models order lifecycle changes as an append-only event stream. The current order state is rebuilt by replaying its events.

## Architecture
- Spring Boot REST layer
- Service layer enforces valid state transitions
- JPA event store persists immutable order events
- H2 file database for local development
- Order projection is calculated by replaying ordered events

## Features
- Create an order with a positive amount
- Capture payment for a pending order
- Ship a paid order
- Cancel an unpaid order
- Read current order projection
- Inspect full event history
- Versioned events with a unique order/version constraint

## Run
Requires JDK 21 and Maven.

```bash
mvn spring-boot:run
```

API base: http://localhost:8080/api/orders

## Example
```bash
curl -X POST http://localhost:8080/api/orders -H "Content-Type: application/json" -d '{"amount":125.50}'
```

Use the returned orderId with `/capture-payment`, then `/ship`. A transition that violates the lifecycle returns HTTP 409.

## Scope and limitations
This is a focused event-sourcing learning project, not a production order platform. It uses a local H2 store and a simple append strategy; production concurrency requires aggregate-level optimistic locking or serialized command handling. Authentication, inventory reservation, payment-provider integration, outbox delivery, snapshots, and distributed messaging are not included.

## Author
Elias Abdu — https://github.com/elias-lgtm
