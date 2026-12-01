import json
from pathlib import Path

scenarios_path = Path(__file__).parent / "golden_dataset" / "scenarios.json"
scenarios = json.loads(scenarios_path.read_text(encoding="utf-8"))

print("\n=== RANK AI HARNESS: GOLDEN DATASET BENCHMARK SCENARIOS ===\n")
for s in scenarios:
    print(f"[{s['id']}] {s['title']} (Expected: {s['expected_gate']} | Stack: {s['stack']})")
    print(f"  Prompt : {s['prompt']}")
    print(f"  Verify : python evals-and-guardrails/run_eval_pipeline.py --task-id \"{s['id']}\"")
    print("-" * 78)
