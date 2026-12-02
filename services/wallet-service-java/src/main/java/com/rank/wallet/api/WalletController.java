package com.rank.wallet.api;

import com.rank.wallet.application.DepositService;
import com.rank.wallet.application.SaferGamblingException;
import com.rank.wallet.domain.WalletLedgerEntry;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/wallets")
@CrossOrigin(origins = "http://localhost:5173")
public class WalletController {

    private final DepositService depositService;

    public WalletController(DepositService depositService) {
        this.depositService = depositService;
    }

    @PostMapping("/deposits")
    public ResponseEntity<?> deposit(
            @RequestHeader("X-Idempotency-Key") String idempotencyKey,
            @RequestHeader(value = "X-Correlation-Id", required = false) String correlationId,
            @Valid @RequestBody DepositRequest request
    ) {
        try {
            WalletLedgerEntry entry = depositService.executeDeposit(
                    request.playerId(),
                    request.playerStatus(),
                    request.amount(),
                    idempotencyKey,
                    correlationId
            );
            return ResponseEntity.ok(Map.of(
                    "ledgerId", entry.getId(),
                    "playerId", entry.getPlayerId(),
                    "amount", entry.getAmount(),
                    "currency", entry.getCurrency(),
                    "balance", depositService.getBalance(request.playerId())
            ));
        } catch (SaferGamblingException ex) {
            return ResponseEntity.status(HttpStatus.UNPROCESSABLE_CONTENT)
                    .body(Map.of("error", "SAFER_GAMBLING_BLOCK", "message", ex.getMessage()));
        }
    }

    @GetMapping("/{playerId}/balance")
    public ResponseEntity<Map<String, Object>> balance(@PathVariable String playerId) {
        BigDecimal balance = depositService.getBalance(playerId);
        return ResponseEntity.ok(Map.of("playerId", playerId, "currency", "GBP", "balance", balance));
    }
}
