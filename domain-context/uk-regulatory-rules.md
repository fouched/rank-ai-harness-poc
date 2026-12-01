# UKGC & Safer-Gambling Engineering Rules (Rank Group POC)

1. **Self-Exclusion & Cooling-Off Gate (MANDATORY):**
   - Any wallet deposit, bonus opt-in, or wager endpoint MUST synchronously verify player status (`ACTIVE`, not `SELF_EXCLUDED` or `COOLING_OFF`) before mutating state.
   - VIP or "fast-track" flags MUST NEVER bypass safer-gambling status or deposit limit checks.

2. **Immutable Ledger & Idempotency (MANDATORY):**
   - Player wallet balances must NEVER be updated via blind `UPDATE balance = balance + amount` statements.
   - Every balance change must append an immutable `WalletLedgerEntry` and require a unique `X-Idempotency-Key` header.

3. **Monetary Precision (MANDATORY):**
   - Java backend MUST use `java.math.BigDecimal` with explicit rounding (`RoundingMode.HALF_EVEN`) and ISO currency codes (`GBP`). `double` and `float` are strictly prohibited.
   - React/TypeScript frontend MUST represent monetary values as integer minor units (pence) or formatted strings, never floating-point math for validation.

4. **Regulatory Audit Trail (MANDATORY):**
   - Every wallet mutation or bonus state transition must emit a structured audit event containing `playerId`, `correlationId`, `timestampUtc`, `action`, and `outcome`.
