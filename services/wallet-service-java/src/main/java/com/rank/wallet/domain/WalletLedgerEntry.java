package com.rank.wallet.domain;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "wallet_ledger_entries", uniqueConstraints = {
        @UniqueConstraint(name = "uk_idempotency_key", columnNames = "idempotencyKey")
})
public class WalletLedgerEntry {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(nullable = false, updatable = false)
    private String playerId;

    @Column(nullable = false, updatable = false, unique = true)
    private String idempotencyKey;

    @Column(nullable = false, updatable = false, precision = 19, scale = 4)
    private BigDecimal amount;

    @Column(nullable = false, updatable = false, length = 3)
    private String currency;

    @Column(nullable = false, updatable = false)
    private String entryType;

    @Column(nullable = false, updatable = false)
    private Instant createdAtUtc;

    protected WalletLedgerEntry() {}

    public WalletLedgerEntry(String playerId, String idempotencyKey, BigDecimal amount, String currency, String entryType) {
        this.playerId = playerId;
        this.idempotencyKey = idempotencyKey;
        this.amount = amount.setScale(4, RoundingMode.HALF_EVEN);
        this.currency = currency;
        this.entryType = entryType;
        this.createdAtUtc = Instant.now();
    }

    public UUID getId() { return id; }
    public String getPlayerId() { return playerId; }
    public String getIdempotencyKey() { return idempotencyKey; }
    public BigDecimal getAmount() { return amount; }
    public String getCurrency() { return currency; }
    public String getEntryType() { return entryType; }
    public Instant getCreatedAtUtc() { return createdAtUtc; }
}
