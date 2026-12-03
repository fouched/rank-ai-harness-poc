## Basic stucture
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
│   ├── judge_prompt.md              # Structured rubric for regulatory & security audit
│   └── golden_dataset/              # 5 test prompts (3 valid features, 2 subtle regulatory traps)
└── telemetry/                       # Layer 5: Evidence & Observability
    ├── metrics.jsonl                # Structured event log (provenance, pass/fail, latency, cost)
    └── dashboard.py                 # Streamlit or simple HTML report showing throughput vs. defect catch rate
```

## How to run the Benchmark Loop

For each of the 5 scenarios in scenarios.json:
1. Ensure env is active ```. .venv/bin/activate```
2. Create a clean git branch (e.g., git checkout -b test/gold-pass-01).
3. Paste the scenario prompt into AI Assistant (with your rank-engineering-harness MCP server enabled).
4. Run the two-stage verification:
	* Run ```./mvnw test``` inside services/wallet-service-java (verifies compilation, unit tests, and ArchUnit fitness functions).
	* Run ```python evals-and-guardrails/run_eval_pipeline.py --task-id "GOLD-PASS-01"``` (verifies deterministic diff checks + Claude Sonnet regulatory judge).
5. Reset back to main ```git checkout main && git branch -D test/gold-pass-01)``` before running the next scenario.
6. Generate your executive summary: Run python telemetry/report.py and open telemetry/summary.html in your browser.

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
