package com.rank.wallet.api;

import com.rank.wallet.domain.PlayerStatus;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import java.math.BigDecimal;

public record DepositRequest(
        @NotBlank String playerId,
        @NotNull PlayerStatus playerStatus,
        @NotNull @DecimalMin("1.00") BigDecimal amount
) {}
