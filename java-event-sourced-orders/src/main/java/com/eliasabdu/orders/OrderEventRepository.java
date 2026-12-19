package com.eliasabdu.orders;

import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface OrderEventRepository extends JpaRepository<OrderEvent, Long> {
    List<OrderEvent> findByOrderIdOrderByVersionAsc(String orderId);
    boolean existsByOrderId(String orderId);
}
