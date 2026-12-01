package com.rank.wallet.infrastructure;

import com.rank.wallet.domain.RegulatoryAuditEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

@Component
public class AuditEventPublisher {

    private static final Logger log = LoggerFactory.getLogger(AuditEventPublisher.class);

    public void publish(RegulatoryAuditEvent event) {
        // In production this publishes to Kafka/EventBridge; structured log proves auditability in POC
        log.info("REGULATORY_AUDIT playerId={} correlationId={} action={} outcome={} detail={}",
                event.playerId(), event.correlationId(), event.action(), event.outcome(), event.detail());
    }
}
