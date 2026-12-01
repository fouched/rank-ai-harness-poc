package com.rank.wallet.domain;

import java.time.Instant;

public record RegulatoryAuditEvent(
        String playerId,
        String correlationId,
        Instant timestampUtc,
        String action,
        String outcome,
        String detail
) {}
