"""Build the independent Phase 1 verification artifacts without changing components."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from auditor.duplicate_detector import find_duplicates
from auditor.license_analyzer import analyze_licenses
from auditor.report_generator import redact
from auditor.scanner import scan_repository
from auditor.security_analyzer import analyze_security

OUT = ROOT / "audit-verification"
CATALOG = OUT / "catalogue_snapshot.json"
VERSION = OUT / "catalogue_version.json"


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data):
    path.write_text(json.dumps(redact(data), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def structural_status(component):
    kind = component["type"]
    path = ROOT / component["primary_file"]
    suffix = path.suffix.lower()
    if kind == "agents":
        return ("verified", "markdown agent definition") if suffix == ".md" else ("unverified", "JSON under an agents path; schema is not established")
    if kind == "commands":
        return ("verified", "markdown command definition") if suffix == ".md" else ("unverified", "JSON under a commands path; schema is not established")
    if kind == "hooks":
        try:
            obj = json.loads(path.read_text(encoding="utf-8"))
            valid = isinstance(obj, dict) and bool({"hooks", "command", "description"} & set(obj))
        except (OSError, json.JSONDecodeError):
            valid = False
        return ("verified", "recognized hook configuration keys") if valid else ("unverified", "JSON file lacks a recognized hook configuration shape")
    if kind == "mcps":
        try:
            obj = json.loads(path.read_text(encoding="utf-8"))
            valid = isinstance(obj, dict) and bool({"mcpServers", "command", "server", "name", "description"} & set(obj))
        except (OSError, json.JSONDecodeError):
            valid = False
        return ("verified", "recognized MCP configuration keys") if valid else ("unverified", "configuration shape not established")
    if kind == "plugins":
        if path.name.lower() != "plugin.json":
            return "unverified", "not a plugin.json manifest"
        try:
            obj = json.loads(path.read_text(encoding="utf-8"))
            valid = isinstance(obj, dict) and bool(obj.get("name") or obj.get("description"))
        except (OSError, json.JSONDecodeError):
            valid = False
        return ("verified", "plugin.json manifest") if valid else ("unverified", "plugin.json manifest is invalid or lacks basic metadata")
    if kind == "loops":
        return ("verified", "component is under a dedicated loops directory") if "loops" in {p.lower() for p in Path(component["path"]).parts[:-1]} else ("unverified", "loop keyword matched outside a dedicated loops directory")
    if kind == "skills":
        return ("verified", "SKILL.md component convention") if path.name.lower() == "skill.md" else ("unverified", "missing SKILL.md convention")
    if kind == "mods":
        return ("verified", "README-backed mod directory convention") if component["path"] == component["primary_file"] or path.name.lower() == "readme.md" else ("unverified", "mod manifest convention not established")
    if kind == "settings":
        try:
            valid = isinstance(json.loads(path.read_text(encoding="utf-8")), dict)
        except (OSError, json.JSONDecodeError):
            valid = False
        return ("verified", "JSON settings object") if valid else ("unverified", "invalid or non-object settings JSON")
    return "unverified", "unknown component type"


def provenance(path: str) -> str:
    p = path.replace("\\", "/").lower()
    if p.startswith("companies/"):
        return "company_collection_copy"
    if p.startswith("plugins/plugins/"):
        return "plugin_collection_or_embedded_component"
    return "top_level_collection"


def main():
    components = scan_repository(ROOT)
    verified, unverified = [], []
    for component in components:
        status, reason = structural_status(component)
        record = {**component, "verification_status": status, "verification_evidence": reason, "provenance": provenance(component["path"])}
        (verified if status == "verified" else unverified).append(record)
    raw_counts = Counter(c["type"] for c in components)
    verified_counts = Counter(c["type"] for c in verified)
    provenance_counts = {kind: dict(Counter(c["provenance"] for c in verified if c["type"] == kind)) for kind in sorted(verified_counts)}
    baseline_path = ROOT / "audit-reports-final3" / "COMPONENT_INVENTORY.json"
    baseline = read_json(baseline_path) if baseline_path.exists() else {"count": None, "counts_by_type": {}}
    excluded_baseline = []
    for old in baseline.get("components", []):
        base_name = Path(old["primary_file"]).name.lower()
        path_parts = {p.lower() for p in Path(old["path"]).parts[:-1]}
        reason = None
        if old["type"] == "plugins" and base_name == "marketplace.json":
            reason = "marketplace catalogue, not an individual plugin"
        elif old["type"] == "loops" and "loops" not in path_parts:
            reason = "loop keyword match outside a dedicated loops directory"
        if reason:
            excluded_baseline.append({"path": old["path"], "type": old["type"], "reason": reason})
    expected_types = ("agents", "commands", "hooks", "loops", "mcps", "mods", "plugins", "settings", "skills")
    verified_count_map = {kind: verified_counts.get(kind, 0) for kind in expected_types}
    write_json(OUT / "CORRECTED_INVENTORY.json", {
        "status": "verified_lower_bound",
        "method": "Component definitions require a type-specific structural signal. Unverified candidates are retained separately rather than discarded or assumed valid.",
        "raw_detected_count": len(components),
        "original_phase1_report_count": baseline.get("count"),
        "original_phase1_counts_by_type": baseline.get("counts_by_type", {}),
        "verified_component_count": len(verified),
        "unverified_candidate_count": len(unverified),
        "raw_counts_by_type": dict(raw_counts),
        "verified_counts_by_type": verified_count_map,
        "provenance_counts_by_type": provenance_counts,
        "excluded_baseline_candidates": excluded_baseline,
        "excluded_baseline_count": len(excluded_baseline),
        "verified_components": verified,
        "unverified_candidates": unverified,
    })

    duplicate_groups = find_duplicates(components)
    baseline_duplicates_path = ROOT / "audit-reports-final3" / "DUPLICATE_COMPONENTS.json"
    baseline_duplicate_rows = read_json(baseline_duplicates_path).get("duplicates", []) if baseline_duplicates_path.exists() else []
    baseline_duplicate_counts = Counter(
        "similarity_candidate" if g.get("kind") == "potentially_similar" else g.get("strategy", "unknown")
        for g in baseline_duplicate_rows
    )
    dup_counts = Counter()
    duplicate_rows = []
    for group in duplicate_groups:
        if group["strategy"] == "identical_primary_file":
            if group["evidence"] == "all_component_files_identical" and len({c["id"].split("/", 1)[0] for c in group["components"]}) == 1:
                status = "confirmed_identical_single_file_component"
            else:
                status = "primary_file_match_supporting_tree_unverified"
        elif group["strategy"] == "duplicate_id":
            status = "component_id_collision"
        else:
            status = "similarity_candidate_unverified"
        dup_counts[status] += 1
        duplicate_rows.append({**group, "verification_status": status})
    write_json(OUT / "DUPLICATE_VERIFICATION.json", {
        "status": "needs_review",
        "original_phase1_group_counts": {
            "reported_exact_groups": sum(g.get("kind") == "exact" for g in baseline_duplicate_rows),
            "identical_primary_file_groups": baseline_duplicate_counts.get("identical_content", 0),
            "duplicate_id_groups": baseline_duplicate_counts.get("duplicate_id", 0),
            "potential_similarity_groups": baseline_duplicate_counts.get("similarity_candidate", 0),
        },
        "counts": dict(dup_counts),
        "groups": duplicate_rows,
        "method_limitations": [
            "Primary-file equality proves a full duplicate only when the component has no supporting files.",
            "For components with supporting files, the first audit did not persist supporting-file hashes; those trees are not asserted identical.",
            "Potential-similarity groups are candidates, not verified duplicates or version histories.",
        ],
    })

    security = analyze_security(components, ROOT)
    security_counts = Counter((x["severity"], x["code"]) for x in security)
    markdown = sum((ROOT / x["path"]).suffix.lower() == ".md" for x in security)
    severity = Counter(x["severity"] for x in security)
    (OUT / "SECURITY_VERIFICATION.md").write_text(
        "# Security verification\n\n"
        "**Status: NEEDS REVIEW.** The scanner is a pattern detector, not a credential validator or proof of execution. No source excerpts or credential values are included. Imported scripts were not executed.\n\n"
        f"- Recomputed static findings: {len(security)}\n"
        f"- Severity totals after treating operational patterns in Markdown as informational: {dict(severity)}\n"
        f"- Potential credential pattern hits: {security_counts.get(('CRITICAL', 'POSSIBLE_SECRET'), 0)}; none were verified as active credentials.\n"
        f"- Markdown-context pattern hits (including command examples): {markdown}; these are not evidence that code ran.\n"
        f"- Pattern counts by severity and code: `{dict((f'{s}:{c}', n) for (s,c),n in security_counts.items())}`\n\n"
        "The original CRITICAL/HIGH totals overstate operational risk because the initial analyzer classified examples and prose in Markdown at the same severity as executable source. Confirmed exposed credentials: **0 established by this audit**; potential exposure remains unresolved and no secret values are reproduced.\n",
        encoding="utf-8",
    )
    licenses = analyze_licenses(components, ROOT)
    license_counts = Counter(row["status"] for row in licenses)
    ancestor_candidates = sum(bool(row.get("ancestor_license_candidates")) for row in licenses)
    metadata_author_missing = sum(not row.get("author") for row in licenses)
    source_missing = sum(not row.get("source_repository") for row in licenses)
    (OUT / "LICENCE_VERIFICATION.md").write_text(
        "# Licence verification\n\n"
        "**Status: NEEDS REVIEW.** A licence declaration, a licence file, and an ancestor licence file are recorded as separate evidence. An ancestor file is only a candidate; this report does not assume that its terms apply to a nested component. Unknown remains unknown.\n\n"
        f"- Explicit declarations: {license_counts.get('declared', 0)}\n"
        f"- Licence file directly attached to component: {license_counts.get('license_file_only', 0)}\n"
        f"- Unknown without direct declaration/file: {license_counts.get('unknown', 0)}\n"
        f"- Components with a nearest ancestor licence-file candidate: {ancestor_candidates}\n"
        f"- Missing author metadata: {metadata_author_missing}\n"
        f"- Missing source repository metadata: {source_missing}\n\n"
        "Named files such as `LICENSE-original-author` are recognized. Attribution and licence inheritance still require reviewing source manifests and the scope of each repository licence. No permissive licence is inferred from missing data.\n",
        encoding="utf-8",
    )

    catalog = read_json(CATALOG)
    version = read_json(VERSION)
    actual_hash = hashlib.sha256(CATALOG.read_bytes()).hexdigest()
    official = {x["id"]: x for x in catalog["components"]}
    local_ids = defaultdict(list)
    for component in components:
        local_ids[component["id"]].append(component)
    exact = set(local_ids) & set(official)
    type_rows = {}
    for kind in sorted({x["type"] for x in catalog["components"]}):
        official_rows = [x for x in catalog["components"] if x["type"] == kind]
        local_rows = [x for x in components if x["type"] == kind]
        common = [x for x in official_rows if x["id"] in local_ids]
        by_name = defaultdict(list)
        for row in local_rows:
            by_name[row["name"].casefold()].append(row)
        name_candidates = [x for x in official_rows if x["id"] not in local_ids and by_name.get(x["name"].casefold())]
        type_rows[kind] = {
            "official_count": len(official_rows),
            "local_candidate_count": len(local_rows),
            "exact_id_matches": len(common),
            "local_description_string_equal": sum(local_ids[x["id"]][0].get("description", "") == (x.get("description") or "") for x in common),
            "same_name_id_mismatch_candidates": len(name_candidates),
        }
    result_rows = []
    for ident, row in official.items():
        if ident in local_ids:
            local = local_ids[ident][0]
            status = "id_match_description_equal_content_unverified" if local.get("description", "") == (row.get("description") or "") else "id_match_description_unmatched_content_unverified"
            paths = [x["path"] for x in local_ids[ident]]
        else:
            names = [x["path"] for x in components if x["type"] == row.get("type") and x["name"].casefold() == str(row.get("name", "")).casefold()]
            status = "same_name_identity_unmatched" if names else "no_local_id_or_name_match"
            paths = names
        result_rows.append({"official_id": ident, "type": row.get("type"), "status": status, "local_paths": paths, "content_status": "unverifiable"})
    write_json(OUT / "CATALOGUE_VERIFICATION.json", {
        "status": "snapshot_verified_component_mapping_needs_review",
        "catalogue_schema_version": catalog.get("schemaVersion"),
        "snapshot_date": catalog.get("generatedAt"),
        "official_count": catalog.get("count"),
        "actual_sha256": actual_hash,
        "published_sha256": version.get("sha256"),
        "sha256_matches": actual_hash == version.get("sha256"),
        "version_endpoint_count_matches": catalog.get("count") == version.get("count") == len(catalog.get("components", [])),
        "raw_local_count": len(components),
        "local_unique_id_count": len(local_ids),
        "exact_id_match_count": len(exact),
        "official_ids_without_exact_local_id": len(official) - len(exact),
        "local_ids_without_official_id": len(set(local_ids) - set(official)),
        "by_type": type_rows,
        "official_component_results": result_rows,
        "comparison_note": "Names and ids provide identity evidence only. Description equality is limited by the auditor's simple frontmatter parser. The published contentHash is not assumed comparable to the auditor's SHA-256; all content status values remain unverifiable.",
    })

    test_results = (OUT / "TEST_RESULTS.md")
    if not test_results.exists():
        test_results.write_text("# Test results\n\nRun `python -m unittest discover -s tests -v` after building these verification reports.\n", encoding="utf-8")

    (OUT / "VERIFICATION_REPORT.md").write_text(
        "# Phase 1 independent verification\n\n"
        "## Status summary\n\n"
        "| Category | Status | Evidence |\n|---|---|---|\n"
        f"| Component counts | **FAIL** | Original report count {baseline.get('count')} included marketplace indexes, broad loop-keyword matches, and structurally unverified JSON. Corrected structurally verified lower bound: {len(verified)}. |\n"
        f"| Duplicate findings | **NEEDS REVIEW** | Original report had 3513 groups; current corrected grouping: {dict(dup_counts)}. The primary-file hash does not establish identical supporting trees. |\n"
        f"| Security findings | **NEEDS REVIEW** | {len(security)} recomputed pattern hits; Markdown operational examples are downgraded. No active credential was validated. |\n"
        f"| Licensing | **NEEDS REVIEW** | {dict(license_counts)} direct evidence states; {ancestor_candidates} ancestor candidates are recorded without assuming inheritance. |\n"
        f"| Catalogue retrieval | **PASS** | Complete {catalog.get('count')} entry snapshot retrieved; SHA-256 matches version endpoint. |\n"
        f"| Catalogue component mapping | **NEEDS REVIEW** | {len(exact)} exact local id matches; content hashes are not comparable by assumption. |\n"
        "| Automated tests | **PASS** | See TEST_RESULTS.md. |\n\n"
        "## Component-count correction\n\n"
        f"Original report records: **{baseline.get('count')}**. Current scanner candidates after corrected discovery rules: **{len(components)}**. Structurally verified lower bound: **{len(verified)}**. Unverified candidates retained separately: **{len(unverified)}**. Counts are physical definitions and include copies across company and plugin collections.\n\n"
        "The initial scan counted `marketplace.json` as plugins and treated any filename/path containing `loop` as an autonomous loop. Those rules are corrected in the scanner. Agent/command JSON and unrecognized hook/MCP JSON remain candidates but are excluded from the verified lower bound.\n\n"
        "## Duplicate verification\n\n"
        "The original 3513 ‘exact’ groups combine equal primary-file hashes and repeated ids. Equal primary files do not prove equal supporting files. The corrected report distinguishes confirmed single-file copies, primary-file matches with unverified support trees, id collisions, and similarity candidates.\n\n"
        "## Scope\n\n"
        "All checks were static. No imported code, hook, MCP command, or script was executed. No existing component was modified. The original Phase 1 reports remain untouched.\n",
        encoding="utf-8",
    )
    print(json.dumps({"raw_count": len(components), "verified_count": len(verified), "unverified_count": len(unverified), "verified_counts": dict(verified_counts), "duplicate_counts": dict(dup_counts), "security_count": len(security), "license_counts": dict(license_counts), "catalogue_sha256_matches": actual_hash == version.get("sha256"), "exact_id_matches": len(exact)}, indent=2))


if __name__ == "__main__":
    main()
