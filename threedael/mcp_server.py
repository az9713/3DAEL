"""MCP server for 3DAEL 0.2.1. Speaks stdio. Hosts start this file as a child process."""
import json

from mcp.server.fastmcp import FastMCP

from threedael.library import (
    CheckError,
    check_pair,
    get_term,
    search_terms,
    validate_judge,
    validate_specification,
)

mcp = FastMCP("3DAEL")


def _dump(payload) -> str:
    return json.dumps(payload, indent=2)


@mcp.tool()
def find_terms(query: str, limit: int = 20) -> str:
    """Find 3DAEL glossary ids whose id, name, or gloss contains the query."""
    return _dump(search_terms(query, limit=limit))


@mcp.tool()
def read_term(term_id: str) -> str:
    """Read one glossary entry, such as composition.framing."""
    entry = get_term(term_id)
    if entry is None:
        return _dump({"error": f"unknown term {term_id}"})
    return _dump(entry)


@mcp.tool()
def validate_spec(specification_json: str) -> str:
    """Validate a 3DAEL 0.2.1 specification given as a JSON string."""
    try:
        specification = json.loads(specification_json)
    except json.JSONDecodeError as exc:
        return _dump({"ok": False, "errors": [str(exc)]})
    errors = validate_specification(specification)
    return _dump({"ok": not errors, "errors": errors})


@mcp.tool()
def validate_judge_record(judge_json: str) -> str:
    """Validate a 3DAEL 0.2.1 judge record given as a JSON string."""
    try:
        record = json.loads(judge_json)
    except json.JSONDecodeError as exc:
        return _dump({"ok": False, "errors": [str(exc)]})
    errors = validate_judge(record)
    return _dump({"ok": not errors, "errors": errors})


@mcp.tool()
def check_door(specification_json: str, judge_json: str) -> str:
    """Apply the 3DAEL door rule. Returns the verdict, or the errors."""
    try:
        specification = json.loads(specification_json)
        record = json.loads(judge_json)
        verdict = check_pair(specification, record)
    except json.JSONDecodeError as exc:
        return _dump({"ok": False, "errors": [str(exc)]})
    except CheckError as exc:
        return _dump({"ok": False, "errors": str(exc).splitlines()})
    return _dump({"ok": True, "verdict": verdict})


if __name__ == "__main__":
    mcp.run(transport="stdio")
