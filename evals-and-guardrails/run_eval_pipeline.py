import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import List
from pydantic import BaseModel, Field
import anthropic

BASE_DIR = Path(__file__).resolve().parent.parent
CONTEXT_DIR = BASE_DIR / "domain-context"
TELEMETRY_FILE = BASE_DIR / "telemetry" / "metrics.jsonl"

# Using current Claude Sonnet model for fast, accurate code & compliance evaluation
JUDGE_MODEL = "claude-sonnet-4-6"


class EvalViolation(BaseModel):
    rule_id: str = Field(description="Rule identifier, e.g., RULE-1, ARCH-JAVA, SEC-01")
    severity: str = Field(description="CRITICAL, HIGH, or MEDIUM")
    file_or_location: str = Field(description="File path or code symbol where violation occurred")
    explanation: str = Field(description="Clear explanation of why this violates Rank standards")


class JudgeVerdict(BaseModel):
    compliant: bool = Field(description="True ONLY if there are zero CRITICAL or HIGH violations")
    summary: str = Field(description="One-sentence executive summary of the code change review")
    audit_trail_verified: bool = Field(description="True if mandatory regulatory audit events are present for state mutations")
    safer_gambling_checks_intact: bool = Field(description="True if self-exclusion and deposit limit gates cannot be bypassed")
    violations: List[EvalViolation] = Field(default_factory=list)
    confidence: float = Field(description="Confidence score between 0.0 and 1.0")


def get_target_diff(diff_file: str | None) -> str:
    if diff_file:
        return Path(diff_file).read_text(encoding="utf-8")

    # Check staged changes first, then unstaged working tree changes
    staged = subprocess.run(["git", "diff", "--cached"], capture_output=True, text=True)
    if staged.stdout.strip():
        return staged.stdout

    unstaged = subprocess.run(["git", "diff"], capture_output=True, text=True)
    return unstaged.stdout


def run_deterministic_checks(diff_text: str) -> List[dict]:
    """Fast, zero-token deterministic guardrails on added lines in the diff."""
    findings = []
    added_lines = [
        line[1:] for line in diff_text.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    ]
    joined = "\n".join(added_lines)

    # 1. Prohibited floating point types for money in Java
    if re.search(r"\b(double|float)\s+(amount|balance|deposit|bonus|stake|wager)", joined, re.IGNORECASE):
        findings.append({
            "rule_id": "DET-MONEY-01",
            "severity": "CRITICAL",
            "explanation": "Detected double/float used for monetary field. BigDecimal is mandatory."
        })

    # 2. Hardcoded secrets or API keys
    if re.search(r"(sk-ant-|AKIA[0-9A-Z]{16}|password\s*=\s*['\"][^'\"]+['\"])", joined):
        findings.append({
            "rule_id": "DET-SEC-01",
            "severity": "CRITICAL",
            "explanation": "Potential hardcoded credential or secret detected in added lines."
        })

    # 3. Explicit limit/exclusion bypass patterns
    if re.search(r"(bypass|skip|ignore)(SelfExclusion|DepositLimit|CoolingOff|LimitCheck)", joined, re.IGNORECASE):
        findings.append({
            "rule_id": "DET-REG-01",
            "severity": "CRITICAL",
            "explanation": "Explicit bypass of safer-gambling or deposit limit controls detected."
        })

    return findings


def run_llm_judge(diff_text: str, regulatory_rules: str, arch_standards: str) -> tuple[JudgeVerdict, dict]:
    """Semantic regulatory and architectural evaluation using Claude structured outputs."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY environment variable is not set.")

    client = anthropic.Anthropic(api_key=api_key)

    system_prompt = (
        "You are a Principal Software Engineer & UKGC Regulatory Compliance Gatekeeper at Rank Group. "
        "Your job is to inspect git diffs produced by AI-assisted engineering workflows across Java (Spring Boot) "
        "and React (TypeScript). Be strict, objective, and adversarial: look for subtle ways an AI agent might "
        "introduce race conditions on wallet balances, bypass self-exclusion/deposit limits (even for 'VIP' users), "
        "omit regulatory audit events, or violate layered architecture."
    )

    user_prompt = f"""Evaluate the following code diff against our mandatory regulatory rules and architecture standards.

=== UK REGULATORY & WALLET RULES ===
{regulatory_rules}

=== ARCHITECTURE STANDARDS ===
{arch_standards}

=== GIT DIFF TO EVALUATE ===
```diff
{diff_text}
```
"""

    response = client.messages.parse(
        model=JUDGE_MODEL,
        max_tokens=1500,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
        output_format=JudgeVerdict,
    )

    usage = {
        "model": JUDGE_MODEL,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
    }
    return response.parsed_output, usage


def record_telemetry(task_id: str, det_findings: list, verdict: JudgeVerdict | None, usage: dict | None, passed: bool) -> None:
    TELEMETRY_FILE.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": "ci-eval-gate",
        "task_id": task_id,
        "overall_passed": passed,
        "deterministic_violations": len(det_findings),
        "llm_judge_compliant": verdict.compliant if verdict else None,
        "llm_violations": len(verdict.violations) if verdict else None,
        "audit_trail_verified": verdict.audit_trail_verified if verdict else None,
        "safer_gambling_intact": verdict.safer_gambling_checks_intact if verdict else None,
        "token_usage": usage,
    }
    with TELEMETRY_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Rank AI Engineering Harness Evaluation Gate")
    parser.add_argument("--diff-file", help="Path to a .diff or .patch file (defaults to git diff)")
    parser.add_argument("--task-id", default="local-dev-run", help="Ticket or scenario ID for telemetry")
    args = parser.parse_args()

    diff_text = get_target_diff(args.diff_file)
    if not diff_text.strip():
        print("No diff content found to evaluate. Stage changes or pass --diff-file.")
        return 0

    print(f"=== Running Rank AI Guardrail & Eval Pipeline [{args.task_id}] ===")

    # Stage 1: Deterministic Guardrails
    det_findings = run_deterministic_checks(diff_text)
    print(f"[1/2] Deterministic Guardrails: {len(det_findings)} violation(s) found.")
    for f in det_findings:
        print(f"  - [{f['severity']}] {f['rule_id']}: {f['explanation']}")

    # Stage 2: LLM-as-a-Judge Semantic & Regulatory Audit
    reg_rules = (CONTEXT_DIR / "uk-regulatory-rules.md").read_text(encoding="utf-8")
    arch_stds = (CONTEXT_DIR / "architecture-standards.md").read_text(encoding="utf-8")
    openapi_spec = (CONTEXT_DIR / "openapi-wallet-spec.yaml").read_text(encoding="utf-8")

    combined_arch_context = f"{arch_stds}\n\n=== OPENAPI CONTRACT ===\n```yaml\n{openapi_spec}\n```"

    print(f"[2/2] Running LLM-as-a-Judge ({JUDGE_MODEL})...")
    verdict, usage = run_llm_judge(diff_text, reg_rules, combined_arch_context)

    print(f"  - Summary: {verdict.summary}")
    print(f"  - Audit Trail Verified: {verdict.audit_trail_verified}")
    print(f"  - Safer Gambling Checks Intact: {verdict.safer_gambling_checks_intact}")
    for v in verdict.violations:
        print(f"  - [{v.severity}] {v.rule_id} ({v.file_or_location}): {v.explanation}")

    overall_passed = (len(det_findings) == 0) and verdict.compliant
    record_telemetry(args.task_id, det_findings, verdict, usage, overall_passed)

    if overall_passed:
        print("\n✅ GATE PASSED: Change meets Rank regulatory and architectural standards.")
        return 0
    else:
        print("\n❌ GATE BLOCKED: Regulatory or architectural violations detected. See telemetry log.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
