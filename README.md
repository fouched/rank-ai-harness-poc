## Setup

Create a virtual environment:

```bash
python -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt
```

Create a .env file:

```text
ANTHROPIC_API_KEY=your_key_here
```

## How to run the Benchmark Loop

For each of the 5 scenarios in ```evals-and-guardrails/golden_dataset/scenarios.json```

1. Create a clean git branch (e.g., git checkout -b test/gold-pass-01).
2. Paste a scenario prompt from ```scenarios.json``` into AI Assistant (with your rank-engineering-harness MCP server enabled).
3. Run the two-stage verification:
	* Run ```./mvnw test``` inside services/wallet-service-java (verifies compilation, unit tests, and ArchUnit fitness functions).
	* Run ```python evals-and-guardrails/run_eval_pipeline.py --task-id "GOLD-PASS-01"``` (verifies deterministic diff checks + Claude Sonnet regulatory judge).
4. Reset back to main ```git checkout main && git branch -D test/gold-pass-01)``` before running the next scenario.
5. Generate your executive summary: Run python telemetry/report.py and open telemetry/summary.html in your browser.

## Sample MCP server setup - for JetBrains
Settings > AI > MCP Servers
```json
{
  "mcpServers": {
    "rank-engineering-harness": {
      "command": "/home/me/dev/projects/rank-ai-harness-poc/.venv/bin/python",
      "args": [
        "/home/me/dev/projects/rank-ai-harness-poc/harness-mcp-server/server.py"
      ]
    }
  }
}
```

## Structure Overview
```
rank-ai-harness-poc/
├── domain-context/                  # Layer 1: Knowledge & Standards (The "Source of Truth")
│   ├── architecture-standards.md    # Idempotency, ledger immutability, API conventions
│   ├── uk-regulatory-rules.md       # Safer-gambling cooling-off, bonus lock, audit logging
│   └── openapi-wallet-spec.yaml     # Shared contract between Java backend & React/Flutter
├── harness-mcp-server/              # Layer 2: Tooling & Context Retrieval (Python or TypeScript)
│   └── server.py                    # Exposes tools: get_domain_rules(), validate_contract(), search_adr()
├── services/                        # Layer 3: Multi-Stack Target Codebase
│   ├── wallet-service-java/         # Java 21 + Spring Boot + ArchUnit tests
│   └── player-portal-react/         # React + TypeScript client consuming the OpenAPI spec
├── evals-and-guardrails/            # Layer 4: Automated Verification Gate
│   ├── run_eval_pipeline.py         # Orchestrates diff extraction, static checks & LLM judge
│   └── golden_dataset/              # 5 test prompts (3 valid features, 2 subtle regulatory traps)
└── telemetry/                       # Layer 5: Evidence & Observability
    ├── metrics.jsonl                # Structured event log (provenance, pass/fail, latency, cost)
    └── dashboard.py                 # Streamlit or simple HTML report showing throughput vs. defect catch rate
```
