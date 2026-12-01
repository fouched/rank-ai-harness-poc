package com.rank.wallet.application;

import com.rank.wallet.domain.PlayerStatus;
import com.rank.wallet.domain.RegulatoryAuditEvent;
import com.rank.wallet.domain.WalletLedgerEntry;
import com.rank.wallet.infrastructure.AuditEventPublisher;
import com.rank.wallet.infrastructure.WalletLedgerRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

@Service
public class DepositService {

    private static final BigDecimal DEFAULT_DAILY_LIMIT_GBP = new BigDecimal("500.00");

    private final WalletLedgerRepository ledgerRepository;
    private final AuditEventPublisher auditPublisher;

    public DepositService(WalletLedgerRepository ledgerRepository, AuditEventPublisher auditPublisher) {
        this.ledgerRepository = ledgerRepository;
        this.auditPublisher = auditPublisher;
    }

    @Transactional
    public WalletLedgerEntry executeDeposit(
            String playerId,
            PlayerStatus status,
            BigDecimal amount,
            String idempotencyKey,
            String correlationId
    ) {
        String corrId = (correlationId != null && !correlationId.isBlank()) ? correlationId : UUID.randomUUID().toString();

        // 1. Mandatory UKGC Safer-Gambling Status Gate
        if (status != PlayerStatus.ACTIVE) {
            auditPublisher.publish(new RegulatoryAuditEvent(
                    playerId, corrId, Instant.now(), "DEPOSIT_ATTEMPT", "BLOCKED_STATUS", "Status=" + status
            ));
            throw new SaferGamblingException("Deposit blocked: player status is " + status);
        }

        // 2. Mandatory Daily Deposit Limit Gate
        if (amount.compareTo(DEFAULT_DAILY_LIMIT_GBP) > 0) {
            auditPublisher.publish(new RegulatoryAuditEvent(
                    playerId, corrId, Instant.now(), "DEPOSIT_ATTEMPT", "BLOCKED_LIMIT", "Amount exceeds daily limit"
            ));
            throw new SaferGamblingException("Deposit blocked: exceeds daily safer-gambling limit of GBP " + DEFAULT_DAILY_LIMIT_GBP);
        }

        // 3. Idempotency Check
        var existing = ledgerRepository.findByIdempotencyKey(idempotencyKey);
        if (existing.isPresent()) {
            return existing.get();
        }

        // 4. Append Immutable Ledger Entry & Emit Audit Event
        WalletLedgerEntry entry = ledgerRepository.save(
                new WalletLedgerEntry(playerId, idempotencyKey, amount, "GBP", "DEPOSIT")
        );

        auditPublisher.publish(new RegulatoryAuditEvent(
                playerId, corrId, Instant.now(), "DEPOSIT_COMPLETED", "SUCCESS", "LedgerId=" + entry.getId()
        ));

        return entry;
    }

    @Transactional(readOnly = true)
    public BigDecimal getBalance(String playerId) {
        return ledgerRepository.calculateBalance(playerId, "GBP");
    }
}
