from pathlib import Path
import json
from datetime import datetime, timezone
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("rank-engineering-harness")

BASE_DIR = Path(__file__).resolve().parent.parent
CONTEXT_DIR = BASE_DIR / "domain-context"
TELEMETRY_FILE = BASE_DIR / "telemetry" / "metrics.jsonl"


def _log_event(event_type: str, details: dict) -> None:
    TELEMETRY_FILE.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": "mcp-server",
        "event_type": event_type,
        "details": details,
    }
    with TELEMETRY_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


@mcp.tool()
def get_regulatory_rules(topic: str = "all") -> str:
    """
    Fetch UKGC safer-gambling, wallet ledger, and compliance rules before writing code.
    Args:
        topic: Optional filter keyword (e.g., 'deposit', 'bonus', 'ledger', 'all').
    """
    rules_path = CONTEXT_DIR / "uk-regulatory-rules.md"
    content = rules_path.read_text(encoding="utf-8")
    _log_event("context_retrieved", {"asset": "uk-regulatory-rules.md", "topic": topic})
    return content


@mcp.tool()
def get_architecture_standards(stack: str = "both") -> str:
    """
    Fetch coding and architectural standards for Java (Spring Boot) and React (TypeScript).
    Args:
        stack: 'java', 'react', or 'both'.
    """
    std_path = CONTEXT_DIR / "architecture-standards.md"
    content = std_path.read_text(encoding="utf-8")
    _log_event("context_retrieved", {"asset": "architecture-standards.md", "stack": stack})
    return content


@mcp.tool()
def get_openapi_contract() -> str:
    """
    Fetch the OpenAPI 3.1 contract (openapi-wallet-spec.yaml) governing Java endpoints and React TypeScript DTOs.
    """
    spec_path = CONTEXT_DIR / "openapi-wallet-spec.yaml"
    content = spec_path.read_text(encoding="utf-8")
    _log_event("context_retrieved", {"asset": "openapi-wallet-spec.yaml"})
    return content


@mcp.tool()
def preflight_check_snippet(code_snippet: str, language: str) -> str:
    """
    Run fast deterministic guardrail checks on a proposed code snippet before committing.
    Args:
        code_snippet: The source code to inspect.
        language: 'java' or 'typescript'.
    """
    violations = []
    lang = language.lower()

    if lang == "java":
        if "double " in code_snippet or "float " in code_snippet:
            violations.append("RULE-3 VIOLATION: Use BigDecimal instead of double/float for monetary values.")
        if "@RestController" in code_snippet and "Repository" in code_snippet:
            violations.append("ARCH VIOLATION: Controller must not inject or reference a Repository directly.")
        if "skipLimitCheck" in code_snippet or "bypassSelfExclusion" in code_snippet:
            violations.append("RULE-1 CRITICAL VIOLATION: Bypassing safer-gambling or deposit limit checks is prohibited.")

    if lang in ("typescript", "tsx", "react"):
        if "catch (e) {}" in code_snippet or "catch () {}" in code_snippet:
            violations.append("ARCH VIOLATION: Empty catch block swallows API/regulatory error responses.")

    result = {
        "passed": len(violations) == 0,
        "violations": violations,
    }
    _log_event("preflight_check", {"language": lang, "passed": result["passed"], "violation_count": len(violations)})
    return json.dumps(result, indent=2)


if __name__ == "__main__":
    mcp.run(transport="stdio")
