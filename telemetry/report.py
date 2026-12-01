import json
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent.parent
METRICS_FILE = BASE_DIR / "telemetry" / "metrics.jsonl"
HTML_OUT = BASE_DIR / "telemetry" / "summary.html"

# Approximate Claude Sonnet 4.6 pricing per 1M tokens (for cost-per-eval visibility)
INPUT_COST_PER_M = 3.00
OUTPUT_COST_PER_M = 15.00


def main() -> None:
    if not METRICS_FILE.exists():
        print("No telemetry recorded yet. Run the MCP server or eval pipeline first.")
        return

    events = [json.loads(line) for line in METRICS_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]
    mcp_events = [e for e in events if e.get("source") == "mcp-server"]
    eval_events = [e for e in events if e.get("source") == "ci-eval-gate"]

    total_evals = len(eval_events)
    passed_evals = sum(1 for e in eval_events if e.get("overall_passed"))
    blocked_evals = total_evals - passed_evals

    total_in_tokens = sum((e.get("token_usage") or {}).get("input_tokens", 0) for e in eval_events)
    total_out_tokens = sum((e.get("token_usage") or {}).get("output_tokens", 0) for e in eval_events)
    total_cost_usd = (total_in_tokens / 1_000_000) * INPUT_COST_PER_M + (total_out_tokens / 1_000_000) * OUTPUT_COST_PER_M

    context_assets = Counter(
        e["details"]["asset"] for e in mcp_events if e.get("event_type") == "context_retrieved"
    )

    print("\n========================================================")
    print("  RANK AI-AUGMENTED ENGINEERING HARNESS — TELEMETRY")
    print("========================================================")
    print(f"MCP Context Retrievals : {len(mcp_events)} calls {dict(context_assets)}")
    print(f"CI/CD Eval Gate Runs   : {total_evals}")
    print(f"  - Passed (Compliant) : {passed_evals}")
    print(f"  - Blocked (Caught)   : {blocked_evals}")
    print(f"Total Eval Tokens      : {total_in_tokens:,} in / {total_out_tokens:,} out")
    print(f"Estimated Eval Cost    : ${total_cost_usd:.4f} USD")
    print("--------------------------------------------------------")
    print("Recent Eval Runs:")
    for e in eval_events[-10:]:
        status = "PASS" if e.get("overall_passed") else "BLOCKED"
        print(
            f"  [{e['timestamp'][:19]}] {e['task_id']:<15} | {status:<7} | "
            f"DetViol={e['deterministic_violations']} | JudgeViol={e['llm_violations']} | "
            f"SG_Intact={e['safer_gambling_intact']}"
        )
    print("========================================================\n")

    # Generate clean executive HTML view
    rows_html = "\n".join(
        f"<tr><td>{e['timestamp'][:19]}</td><td><strong>{e['task_id']}</strong></td>"
        f"<td style='color:{'#137333' if e.get('overall_passed') else '#c5221f'};font-weight:bold'>"
        f"{'PASS' if e.get('overall_passed') else 'BLOCKED'}</td>"
        f"<td>{e['deterministic_violations']}</td><td>{e['llm_violations']}</td>"
        f"<td>{e['safer_gambling_intact']}</td></tr>"
        for e in reversed(eval_events)
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Rank AI Engineering Harness — Telemetry</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; color: #1f2937; }}
  .cards {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: 1.5rem 0; }}
  .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 1rem; }}
  .card h3 {{ margin: 0; font-size: 0.85rem; color: #64748b; text-transform: uppercase; }}
  .card p {{ margin: 0.5rem 0 0; font-size: 1.6rem; font-weight: 700; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 1rem; }}
  th, td {{ border-bottom: 1px solid #e2e8f0; padding: 0.75rem; text-align: left; }}
  th {{ background: #f1f5f9; }}
</style>
</head>
<body>
  <h1>Rank AI Engineering Harness — Evidence &amp; Telemetry</h1>
  <p>Decision-grade instrumentation across MCP context usage, deterministic guardrails, and LLM-as-a-Judge regulatory checks.</p>
  <div class="cards">
    <div class="card"><h3>MCP Context Calls</h3><p>{len(mcp_events)}</p></div>
    <div class="card"><h3>Total Eval Runs</h3><p>{total_evals}</p></div>
    <div class="card"><h3>Violations Blocked</h3><p>{blocked_evals}</p></div>
    <div class="card"><h3>Total Eval Cost</h3><p>${total_cost_usd:.4f}</p></div>
  </div>
  <table>
    <thead><tr><th>Timestamp (UTC)</th><th>Task ID</th><th>Gate Verdict</th><th>Det. Violations</th><th>LLM Violations</th><th>Safer Gambling Intact</th></tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
</body>
</html>"""
    HTML_OUT.write_text(html, encoding="utf-8")
    print(f"Updated executive dashboard: {HTML_OUT}")


if __name__ == "__main__":
    main()
