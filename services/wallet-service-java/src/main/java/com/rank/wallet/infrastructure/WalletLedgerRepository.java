package com.rank.wallet.infrastructure;

import com.rank.wallet.domain.WalletLedgerEntry;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import java.math.BigDecimal;
import java.util.Optional;
import java.util.UUID;

public interface WalletLedgerRepository extends JpaRepository<WalletLedgerEntry, UUID> {

    Optional<WalletLedgerEntry> findByIdempotencyKey(String idempotencyKey);

    @Query("SELECT COALESCE(SUM(e.amount), 0) FROM WalletLedgerEntry e WHERE e.playerId = :playerId AND e.currency = :currency")
    BigDecimal calculateBalance(String playerId, String currency);
}
