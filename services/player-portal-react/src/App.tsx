import { useState } from 'react';
import {
  submitDeposit,
  fetchBalance,
  type PlayerStatus,
} from './api/walletApi';

export function App() {
  const [playerId, setPlayerId] = useState('player-uk-1001');
  const [playerStatus, setPlayerStatus] = useState<PlayerStatus>('ACTIVE');
  const [amount, setAmount] = useState('50.00');
  const [balance, setBalance] = useState<number | null>(null);
  const [statusMessage, setStatusMessage] = useState<{
    type: 'success' | 'error';
    text: string;
  } | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleDeposit = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatusMessage(null);

    // Validate decimal format without float arithmetic
    if (!/^\d+(\.\d{1,2})?$/.test(amount) || Number(amount) < 1) {
      setStatusMessage({
        type: 'error',
        text: 'Enter a valid GBP amount of at least £1.00 (max 2 decimal places).',
      });
      return;
    }

    setSubmitting(true);
    try {
      const idempotencyKey = `dep-${playerId}-${crypto.randomUUID()}`;
      const result = await submitDeposit(
          { playerId, playerStatus, amount },
          idempotencyKey
      );
      setBalance(result.balance);
      setStatusMessage({
        type: 'success',
        text: `Deposit of £${result.amount.toFixed(2)} confirmed (Ledger ID: ${result.ledgerId}).`,
      });
    } catch (err) {
      // Surface UKGC regulatory rejections clearly to the player
      setStatusMessage({
        type: 'error',
        text: err instanceof Error ? err.message : 'Unexpected deposit failure',
      });
    } finally {
      setSubmitting(false);
    }
  };

  const handleRefreshBalance = async () => {
    try {
      const current = await fetchBalance(playerId);
      setBalance(current);
    } catch (err) {
      setStatusMessage({
        type: 'error',
        text: err instanceof Error ? err.message : 'Could not load balance',
      });
    }
  };

  return (
      <main style={{ maxWidth: 480, margin: '2rem auto', fontFamily: 'system-ui, sans-serif' }}>
        <h1>Rank Player Wallet (POC)</h1>
        <p style={{ color: '#555' }}>
          UKGC Safer-Gambling &amp; Idempotent Ledger Demo
        </p>

        <div style={{ padding: '1rem', background: '#f4f6f8', borderRadius: 8, marginBottom: '1.5rem' }}>
          <strong>Current Balance:</strong>{' '}
          {balance !== null ? `£${balance.toFixed(2)}` : 'Not loaded'}{' '}
          <button type="button" onClick={handleRefreshBalance} style={{ marginLeft: 8 }}>
            Refresh
          </button>
        </div>

        <form onSubmit={handleDeposit} style={{ display: 'grid', gap: '1rem' }}>
          <label>
            Player ID
            <input
                type="text"
                value={playerId}
                onChange={(e) => setPlayerId(e.target.value)}
                required
                style={{ display: 'block', width: '100%', padding: 8, marginTop: 4 }}
            />
          </label>

          <label>
            Safer-Gambling Status (Simulated)
            <select
                value={playerStatus}
                onChange={(e) => setPlayerStatus(e.target.value as PlayerStatus)}
                style={{ display: 'block', width: '100%', padding: 8, marginTop: 4 }}
            >
              <option value="ACTIVE">ACTIVE</option>
              <option value="COOLING_OFF">COOLING_OFF</option>
              <option value="SELF_EXCLUDED">SELF_EXCLUDED</option>
            </select>
          </label>

          <label>
            Deposit Amount (GBP)
            <input
                type="text"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                required
                style={{ display: 'block', width: '100%', padding: 8, marginTop: 4 }}
            />
          </label>

          <button type="submit" disabled={submitting} style={{ padding: '10px 16px', cursor: 'pointer' }}>
            {submitting ? 'Processing...' : 'Submit Deposit'}
          </button>
        </form>

        {statusMessage && (
            <div
                role="alert"
                style={{
                  marginTop: '1.25rem',
                  padding: '0.85rem',
                  borderRadius: 6,
                  background: statusMessage.type === 'success' ? '#e6f4ea' : '#fce8e6',
                  color: statusMessage.type === 'success' ? '#137333' : '#c5221f',
                }}
            >
              {statusMessage.text}
            </div>
        )}
      </main>
  );
}

export default App;

