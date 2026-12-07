"""Rebuild specifications/glossary.json from index.html.

Run this only after the handbook rows already carry id attributes, or on a
fresh handbook: it will stamp ids if they are missing. Re-running on a
stamped file is not supported.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"

DIMENSIONS = [
    "geometry", "materials", "lighting", "composition", "art_direction",
    "spatial_coherence", "animation", "physical_fidelity", "interactivity",
    "ui_ux", "performance", "prompt_adherence",
]
METHOD_TERMS = {
    "evidence", "reproducibility", "regression", "severity", "confidence",
    "false positive", "false negative", "inconclusive", "blind comparison",
    "inter-rater reliability", "calibration", "metamorphic testing",
    "adversarial test",
}


def main() -> None:
    html = INDEX.read_text(encoding="utf-8")
    sections = re.split(r'<section id="d\d+">', html)[1:]
    if len(sections) != 12:
        raise SystemExit(f"expected 12 sections, found {len(sections)}")
    entries = []
    for section, dimension in zip(sections, DIMENSIONS):
        rows = re.findall(r'<tr><td id="([^"]+)">([^<]*)</td><td>(.*?)</td></tr>', section)
        for term_id, term, gloss in rows:
            entries.append({
                "id": term_id,
                "dimension": dimension,
                "term": term.strip(),
                "gloss": re.sub(r"<[^>]+>", "", gloss).strip(),
                "role": "method" if term.strip().lower() in METHOD_TERMS else "artifact",
                "alias_of": "composition.visual_hierarchy" if term_id == "ui_ux.visual_hierarchy" else None,
            })
    if len(entries) != 262:
        raise SystemExit(f"expected 262 terms, found {len(entries)}")
    out = Path(__file__).resolve().parent / "glossary.json"
    out.write_text(json.dumps({
        "version": "0.2.1",
        "entries": entries,
        "aliases": [{"id": e["id"], "alias_of": e["alias_of"]} for e in entries if e["alias_of"]],
        "method_terms": [e["id"] for e in entries if e["role"] == "method"],
    }, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out.name} ({len(entries)} terms)")


if __name__ == "__main__":
    main()
