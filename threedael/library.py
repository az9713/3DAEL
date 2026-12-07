"""Load 3DAEL 0.2.1 files and check a specification against a judge record."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SPEC_DIR = ROOT / "specifications"
SPEC_SCHEMA = json.loads((SPEC_DIR / "artifact.schema.json").read_text(encoding="utf-8"))
JUDGE_SCHEMA = json.loads((SPEC_DIR / "judge.schema.json").read_text(encoding="utf-8"))
GLOSSARY = json.loads((SPEC_DIR / "glossary.json").read_text(encoding="utf-8"))
TERM_IDS = {entry["id"] for entry in GLOSSARY["entries"]}
VISUAL = {"geometry", "materials", "lighting", "composition", "art_direction", "spatial_coherence"}


class CheckError(Exception):
    """A specification or judge record failed a 3DAEL rule."""


def read_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def schema_errors(schema: dict, instance: dict) -> list[str]:
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(instance), key=lambda item: list(item.path))
    lines = []
    for error in errors:
        where = "/".join(str(part) for part in error.path) or "(root)"
        lines.append(f"{where}: {error.message}")
    return lines


def known_terms(specification: dict) -> None:
    for row in specification["criteria"]:
        for term_id in row["term_ids"]:
            if term_id not in TERM_IDS:
                raise CheckError(f"{row['id']} cites unknown term {term_id}")


def visual_evidence(specification: dict) -> None:
    for row in specification["criteria"]:
        if row["dimension"] not in VISUAL:
            continue
        if row["evidence"] == ["source_inspection"]:
            raise CheckError(f"{row['id']} uses source inspection as its only evidence")


def expected_verdict(specification: dict, record: dict) -> str:
    by_id = {}
    for row in specification["criteria"]:
        if row["id"] in by_id:
            raise CheckError(f"duplicate criterion id {row['id']}")
        by_id[row["id"]] = row
    failed = False
    open_gate = False
    seen = set()
    for row in record["criteria"]:
        if row["id"] in seen:
            raise CheckError(f"duplicate judge id {row['id']}")
        seen.add(row["id"])
        spec = by_id.get(row["id"])
        if spec is None:
            raise CheckError(f"judge id {row['id']} is not in the specification")
        if not spec["mandatory"]:
            continue
        if row["status"] == "FAIL":
            failed = True
        elif row["status"] != "PASS":
            open_gate = True
    if failed:
        return "FAIL"
    if open_gate:
        return "INCONCLUSIVE"
    return "PASS"


def validate_specification(specification: dict) -> list[str]:
    errors = schema_errors(SPEC_SCHEMA, specification)
    if errors:
        return errors
    try:
        known_terms(specification)
        visual_evidence(specification)
    except CheckError as exc:
        return [str(exc)]
    return []


def validate_judge(record: dict) -> list[str]:
    return schema_errors(JUDGE_SCHEMA, record)


def check_pair(specification: dict, record: dict) -> str:
    problems = validate_specification(specification) + validate_judge(record)
    if problems:
        raise CheckError("\n".join(problems))
    verdict = expected_verdict(specification, record)
    if record["verdict"] != verdict:
        raise CheckError(f"verdict is {record['verdict']}, door rule says {verdict}")
    return verdict


def search_terms(query: str, limit: int = 20) -> list[dict]:
    needle = query.lower().strip()
    hits = []
    for entry in GLOSSARY["entries"]:
        blob = " ".join([entry["id"], entry["term"], entry["gloss"], entry["dimension"]]).lower()
        if needle in blob:
            hits.append({
                "id": entry["id"],
                "term": entry["term"],
                "dimension": entry["dimension"],
                "gloss": entry["gloss"],
                "role": entry["role"],
                "alias_of": entry["alias_of"],
            })
        if len(hits) >= limit:
            break
    return hits


def get_term(term_id: str) -> dict | None:
    for entry in GLOSSARY["entries"]:
        if entry["id"] == term_id:
            return entry
    return None
