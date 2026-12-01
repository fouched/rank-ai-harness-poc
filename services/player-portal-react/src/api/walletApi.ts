export type PlayerStatus = 'ACTIVE' | 'COOLING_OFF' | 'SELF_EXCLUDED';

export interface DepositRequest {
    playerId: string;
    playerStatus: PlayerStatus;
    amount: string; // Decimal string to prevent IEEE-754 floating-point drift
}

export interface DepositSuccessResponse {
    ledgerId: string;
    playerId: string;
    amount: number;
    currency: string;
    balance: number;
}

export interface RegulatoryErrorResponse {
    error: string;
    message: string;
}

const API_BASE = 'http://localhost:8080/api/v1/wallets';

export async function submitDeposit(
    request: DepositRequest,
    idempotencyKey: string
): Promise<DepositSuccessResponse> {
    const response = await fetch(`${API_BASE}/deposits`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Idempotency-Key': idempotencyKey,
            'X-Correlation-Id': crypto.randomUUID(),
        },
        body: JSON.stringify(request),
    });

    const data = await response.json();

    if (!response.ok) {
        const err = data as RegulatoryErrorResponse;
        throw new Error(err.message || `Deposit rejected (HTTP ${response.status})`);
    }

    return data as DepositSuccessResponse;
}

export async function fetchBalance(playerId: string): Promise<number> {
    const response = await fetch(`${API_BASE}/${encodeURIComponent(playerId)}/balance`);
    if (!response.ok) {
        throw new Error(`Failed to fetch balance (HTTP ${response.status})`);
    }
    const data = await response.json();
    return data.balance;
}

