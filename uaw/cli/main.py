from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from pathlib import Path

from uaw import __version__
from uaw.config import ConfigurationError, DEFAULTS, KNOWN_KEYS, config_path, load_config, redact, validate_config, write_config
from uaw.logging_setup import configure_logging
from uaw.cli.exit_codes import ExitCode, for_exception
from uaw.cli.completions import SCRIPTS
from uaw.installer.planner import plan
from uaw.installer.planner import create_plan
from uaw.output.formatter import render
from uaw.registry.adapter import RegistryAdapter, RegistryError
from uaw.registry.discovery import list_categories, search, statistics
from uaw.runtime.environment import doctor
from uaw.installer.compatibility_checker import assess_compatibility
from uaw.installer.engine import InstallationEngine
from uaw.installer.exceptions import InstallationError
from uaw.installer.inventory import InstallationRepository
from uaw.installer.inventory.recovery import RecoveryManager, find_orphans
from uaw.installer.inventory.uninstaller import Uninstaller
from uaw.installer.inventory.verification import verify_all, verify_installation
from uaw.installer.updates import UpdateEngine, RollbackEngine, MultiUpdateCoordinator, detect_updates
from uaw.installer.updates.detector import detect_installation_update
from uaw.installer.updates.backup import BackupManager
from uaw.installer.updates.recovery import UpdateRecovery
from uaw.security.assessment import assess_component
from uaw.security.scanner import SecurityScanner
from uaw.security.security_report import build_report, render_markdown
from uaw.orchestrator import Orchestrator, RegistryDiscovery
from uaw.orchestrator.models.common import model_dict
from uaw.orchestrator.state import SqliteWorkflowStore

_QUIET = False


def _parser():
    parser = argparse.ArgumentParser(prog="uaw", description="Universal AI Workforce CLI.")
    parser.add_argument("--version", action="version", version=f"uaw {__version__}")
    parser.add_argument("--root", help="registry repository root (overrides UAW_ROOT and config)")
    verbosity = parser.add_mutually_exclusive_group()
    verbosity.add_argument("--quiet", action="store_true", help="suppress ordinary result output")
    verbosity.add_argument("--verbose", action="store_true", help="show informational diagnostics")
    verbosity.add_argument("--debug", action="store_true", help="enable debug logging")
    parser.add_argument("--no-color", action="store_true", help="disable colored output")
    parser.add_argument("--non-interactive", action="store_true", default=None, help="never prompt; fail if explicit authorization is missing")
    parser.add_argument("--log-json", action="store_true", help="write structured JSON log records")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("search", help="search component records"); p.add_argument("query", nargs="?"); p.add_argument("--category"); p.add_argument("--author"); p.add_argument("--source"); p.add_argument("--platform"); p.add_argument("--security-status"); p.add_argument("--offset", type=int, default=0); p.add_argument("--limit", type=int, default=20); p.add_argument("--json", action="store_true")
    p = sub.add_parser("info", help="show one component or installation"); p.add_argument("component_id"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("list", help="list component definitions or tracked installations"); p.add_argument("--category"); p.add_argument("--offset", type=int, default=0); p.add_argument("--limit", type=int, default=20); p.add_argument("--installations", action="store_true"); p.add_argument("--scope"); p.add_argument("--platform"); p.add_argument("--status"); p.add_argument("--search"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("stats", help="calculate registry statistics"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("verify", help="validate the registry or tracked installation files"); p.add_argument("installation_id", nargs="?"); p.add_argument("--all", action="store_true"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("doctor", help="inspect the local runtime and registry environment"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("install", help="install inert component files (dry-run unless --confirm is supplied)"); p.add_argument("component_id"); p.add_argument("--dry-run", action="store_true", help="show preflight only; this is the default"); p.add_argument("--confirm", action="store_true", help="authorize file installation after displaying the preflight result"); p.add_argument("--destination", help="explicit destination base"); p.add_argument("--platform", choices=("windows", "linux", "macos", "claude_code", "codex", "gemini_cli", "opencode", "cursor")); p.add_argument("--scope", choices=("user", "project", "workspace", "runtime"), default="user"); p.add_argument("--conflict-policy", choices=("fail_if_exists", "skip_existing", "replace_with_authorization"), default="fail_if_exists"); p.add_argument("--include-optional", action="store_true"); p.add_argument("--category"); p.add_argument("--version"); p.add_argument("--select"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("plan", help="create an explainable, dependency-aware installation proposal"); p.add_argument("component_id"); p.add_argument("--platform", choices=("windows", "linux", "macos")); p.add_argument("--tree", action="store_true"); p.add_argument("--explain", action="store_true"); p.add_argument("--include-optional", action="store_true"); p.add_argument("--destination"); p.add_argument("--scope", choices=("user", "project", "workspace", "runtime"), default="user"); p.add_argument("--category"); p.add_argument("--version"); p.add_argument("--source-preference"); p.add_argument("--select", help="explicit physical component ID to resolve ambiguity"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("locate", help="locate a tracked installation"); p.add_argument("installation_id"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("uninstall", help="dry-run uninstall of verified UAW-owned files"); p.add_argument("installation_id"); p.add_argument("--confirm", action="store_true"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("history", help="show installation and uninstall transaction history"); p.add_argument("--limit", type=int, default=200); p.add_argument("--json", action="store_true")
    p = sub.add_parser("orphans", help="report incomplete installation state without cleanup"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("recover", help="reconcile durable pending installation transactions"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("updates", help="detect available updates for tracked installations"); p.add_argument("--scope"); p.add_argument("--platform"); p.add_argument("--category"); p.add_argument("--all", action="store_true"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("update-info", help="inspect update candidate status for an installation"); p.add_argument("installation_id"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("update-plan", help="create a read-only detailed update plan"); p.add_argument("installation_id", nargs="?"); p.add_argument("--all", action="store_true"); p.add_argument("--tree", action="store_true"); p.add_argument("--explain", action="store_true"); p.add_argument("--include-optional", action="store_true"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("update", help="stage and update installation(s) (dry-run unless --confirm)"); p.add_argument("installation_id", nargs="?"); p.add_argument("--all", action="store_true"); p.add_argument("--confirm", action="store_true"); p.add_argument("--include-optional", action="store_true"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("update-status", help="inspect a coordinated update transaction"); p.add_argument("transaction_id"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("backups", help="list verified and unverified backups for an installation"); p.add_argument("installation_id"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("backup-info", help="inspect and verify one backup"); p.add_argument("backup_id"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("rollback", help="rollback to a preserved backup (dry-run unless --confirm)"); p.add_argument("installation_id"); p.add_argument("--backup"); p.add_argument("--confirm", action="store_true"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("update-history", help="show update and rollback history"); p.add_argument("--installation-id"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("update-recover", help="reconcile interrupted update and rollback transactions"); p.add_argument("--json", action="store_true")
    config = sub.add_parser("config", help="inspect or change validated UAW configuration"); config_sub = config.add_subparsers(dest="config_command", required=True)
    p = config_sub.add_parser("show"); p.add_argument("--json", action="store_true")
    p = config_sub.add_parser("get"); p.add_argument("key"); p.add_argument("--json", action="store_true")
    p = config_sub.add_parser("set"); p.add_argument("key"); p.add_argument("value"); p.add_argument("--json", action="store_true")
    p = config_sub.add_parser("validate"); p.add_argument("--json", action="store_true")
    p = config_sub.add_parser("reset"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("init", help="create the default UAW configuration"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("completions", help="print shell completion script"); p.add_argument("shell", choices=tuple(SCRIPTS)); p.add_argument("--json", action="store_true")
    p = sub.add_parser("browse", help="list registry components by category"); p.add_argument("--category"); p.add_argument("--json", action="store_true")
    orchestrator = sub.add_parser("orchestrator", help="plan and inspect registry-backed workflow foundations"); orchestrator_sub = orchestrator.add_subparsers(dest="orchestrator_command", required=True)
    p = orchestrator_sub.add_parser("plan", help="create a persisted workflow plan without selecting or executing agents"); p.add_argument("request"); p.add_argument("--json", action="store_true")
    p = orchestrator_sub.add_parser("agents", help="discover canonical agent descriptors without executing component content"); p.add_argument("--offset", type=int, default=0); p.add_argument("--limit", type=int, default=20); p.add_argument("--json", action="store_true")
    p = orchestrator_sub.add_parser("status", help="show a persisted workflow"); p.add_argument("workflow_id"); p.add_argument("--json", action="store_true")
    security = sub.add_parser("security", help="read-only static security assessment"); security_sub = security.add_subparsers(dest="security_command", required=True)
    p = security_sub.add_parser("check", help="scan and evaluate security policy for one component"); p.add_argument("component_id"); p.add_argument("--json", action="store_true")
    p = security_sub.add_parser("scan", help="scan one component or a category without executing its content"); p.add_argument("component_id", nargs="?"); p.add_argument("--category"); p.add_argument("--limit", type=int); p.add_argument("--json", action="store_true")
    p = security_sub.add_parser("report", help="emit a redacted security report to stdout"); p.add_argument("component_id"); p.add_argument("--json", action="store_true")
    compatibility = sub.add_parser("compatibility", help="read-only compatibility evidence"); compat_sub = compatibility.add_subparsers(dest="compatibility_command", required=True)
    p = compat_sub.add_parser("check", help="assess OS and AI-platform evidence independently"); p.add_argument("component_id"); p.add_argument("--platform", choices=("claude_code", "codex", "gemini_cli", "opencode", "cursor")); p.add_argument("--os", choices=("windows", "linux", "macos")); p.add_argument("--json", action="store_true")
    policy = sub.add_parser("policy", help="explain security eligibility gates"); policy_sub = policy.add_subparsers(dest="policy_command", required=True)
    p = policy_sub.add_parser("explain", help="scan and explain policy for one component"); p.add_argument("component_id"); p.add_argument("--json", action="store_true")
    return parser


def _page(rows, offset, limit):
    if offset < 0 or limit < 1: raise ValueError("--offset must be >= 0 and --limit must be > 0")
    return {"total": len(rows), "offset": offset, "limit": limit, "results": rows[offset:offset + limit]}


def _print_result(result, as_json, code):
    if not _QUIET: print(render(redact(result), as_json))
    return code


def _read_config_file():
    path = config_path()
    if not path.exists(): return dict(DEFAULTS)
    try: data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc: raise ConfigurationError(f"cannot read configuration: {exc}") from exc
    if not isinstance(data, dict): raise ConfigurationError("configuration root must be an object")
    return data


def _config_command(args):
    path = config_path()
    if args.command == "init":
        if path.exists(): return _print_result({"created": False, "path": str(path), "reason": "configuration already exists"}, args.json, 0)
        saved = write_config(dict(DEFAULTS))
        return _print_result({"created": True, "path": str(saved)}, args.json, 0)
    if args.command == "config" and args.config_command == "reset":
        saved = write_config(dict(DEFAULTS))
        return _print_result({"reset": True, "path": str(saved), "config": DEFAULTS}, args.json, 0)
    raw = _read_config_file()
    if args.command == "config" and args.config_command == "validate":
        result = validate_config(raw); result["path"] = str(path)
        return _print_result(result, args.json, 0 if result["valid"] else int(ExitCode.CONFIGURATION))
    if args.command == "config" and args.config_command == "set":
        if args.key not in KNOWN_KEYS or args.key == "config_version": raise ConfigurationError(f"unknown or read-only key {args.key!r}; valid keys: {', '.join(sorted(KNOWN_KEYS - {'config_version'}))}")
        value = args.value
        if args.key in {"structured_logging", "color", "non_interactive", "encrypt_backups"}:
            if value.casefold() not in {"true", "false"}: raise ConfigurationError(f"{args.key} must be true or false")
            value = value.casefold() == "true"
        elif value.casefold() == "none" and args.key in {"root", "database_path", "log_file"}: value = None
        raw[args.key] = value
        result = validate_config(raw)
        if not result["valid"]: raise ConfigurationError("; ".join(result["errors"]))
        saved = write_config(raw)
        return _print_result({"updated": args.key, "path": str(saved), "value": "<redacted>" if "secret" in args.key.casefold() else value}, args.json, 0)
    effective = load_config()
    if args.command == "config" and args.config_command == "get":
        if args.key not in effective: raise ConfigurationError(f"unknown key {args.key!r}; unknown keys are preserved and must be migrated explicitly")
        return _print_result({"key": args.key, "value": redact({args.key: effective[args.key]})[args.key]}, args.json, 0)
    return _print_result({"path": str(path), "config": redact(effective)}, args.json, 0)


def _run_inventory_cli(args):
    inventory = InstallationRepository.default()
    if args.command == "list":
        rows = inventory.list_installations(category=args.category, scope=args.scope, platform=args.platform, status=args.status, search=args.search)
        return _print_result(_page(rows, args.offset, args.limit), args.json, 0)
    if args.command == "info":
        item = inventory.get_installation(args.component_id)
        return _print_result(item if item else {"error": "installation not found"}, args.json, 0 if item else 1)
    if args.command == "locate":
        item = inventory.get_installation(args.installation_id)
        if not item: return _print_result({"error": "installation not found", "installation_id": args.installation_id}, args.json, 1)
        check = verify_installation(inventory, args.installation_id, persist=False)
        result = {"installation_id": args.installation_id, "component_id": item["component_id"], "destination": item["destination_path"], "exists": Path(item["destination_path"]).is_dir(), "verification_status": check["status"], "warnings": check.get("warnings", [])}
        return _print_result(result, args.json, 0)
    if args.command == "verify":
        if args.installation_id and args.all: raise ValueError("choose one installation ID or --all")
        result = verify_all(inventory) if args.all else verify_installation(inventory, args.installation_id)
        code = 0 if args.all or result.get("status") != "UNVERIFIABLE" else 1
        return _print_result(result, args.json, code)
    if args.command == "uninstall":
        manager = Uninstaller(inventory)
        if args.confirm:
            preview = manager.uninstall(args.installation_id)
            counts = preview.get("counts", {})
            print(f"Uninstall authorization summary: {preview.get('component_name')} [{preview.get('component_id')}]; destination={preview.get('destination')}; tracked={counts.get('tracked', 0)}; verified={counts.get('verified', 0)}; modified={counts.get('modified', 0)}; missing={counts.get('missing', 0)}; untracked={counts.get('untracked', 0)}; eligible={counts.get('eligible_for_removal', 0)}; allowed={preview.get('eligible')}", file=sys.stderr)
            result = manager.uninstall(args.installation_id, confirm=True)
        else: result = manager.uninstall(args.installation_id)
        return _print_result(result, args.json, 0 if result.get("eligible", True) else 2)
    if args.command == "history":
        if args.limit < 1: raise ValueError("--limit must be positive")
        return _print_result({"transactions": inventory.history(limit=args.limit)}, args.json, 0)
    if args.command == "orphans": return _print_result(find_orphans(inventory), args.json, 0)
    if args.command == "recover": return _print_result({"reconciliation": RecoveryManager(inventory).reconcile()}, args.json, 0)
    raise ValueError("unsupported inventory command")


def _run_update_cli(args, inventory, records, root):
    if args.command == "backups":
        manager = BackupManager(inventory)
        result = [{**item, "integrity": manager.verify(item)} for item in inventory.backups(args.installation_id)]
        return _print_result({"backups": result}, args.json, 0)
    if args.command == "backup-info":
        item = inventory.backup(args.backup_id)
        if not item: return _print_result({"error": "backup not found"}, args.json, 1)
        return _print_result({**item, "integrity": BackupManager(inventory).verify(item)}, args.json, 0)
    if args.command == "update-history": return _print_result({"transactions": inventory.lifecycles(args.installation_id)}, args.json, 0)
    if args.command == "updates":
        rows = detect_updates(inventory, records, scope=args.scope, platform=args.platform, category=args.category)
        for item in rows:
            if item["status"] == "UPDATE_AVAILABLE":
                plan = updater.plan(item["installation_id"])
                item["update_eligible"] = plan.get("eligible", False)
                item["eligibility_blockers"] = plan.get("blockers", [])
                item["warnings"] = plan.get("warnings", [])
                if not item["update_eligible"]:
                    blockers = " ".join(item["eligibility_blockers"]).casefold()
                    item["status"] = "SECURITY_BLOCKED" if "security policy" in blockers else "INCOMPATIBLE" if "incompatible" in blockers else "CONFLICTED" if "conflict" in blockers or "ambiguous" in blockers else "NEEDS_REVIEW"
        if not args.all: rows = [item for item in rows if item["status"] == "UPDATE_AVAILABLE"]
        return _print_result({"total": len(rows), "results": rows}, args.json, 0)
    updater = UpdateEngine(inventory, records, root)
    if args.command == "update-info":
        row = inventory.get_installation(args.installation_id)
        if not row: return _print_result({"error": "installation not found"}, args.json, 1)
        result = detect_installation_update(row, records)
        result.pop("candidate_record", None)
        if result.get("status") == "UPDATE_AVAILABLE":
            plan = updater.plan(args.installation_id)
            result.update({"update_eligible": plan.get("eligible", False), "eligibility_blockers": plan.get("blockers", []), "warnings": plan.get("warnings", [])})
        return _print_result(result, args.json, 0)
    if args.command == "update-plan":
        if args.all:
            result = MultiUpdateCoordinator(inventory, records, root).plan(include_optional=args.include_optional)
            return _print_result(result, args.json, 0 if result.get("eligible") else 2)
        if not args.installation_id: return _print_result({"error": "installation_id or --all is required"}, args.json, 2)
        result = updater.plan(args.installation_id, include_optional=args.include_optional)
        if args.tree: result = {"plan": result, "dependency_tree": _tree(result.get("dependencies", {}))}
        if args.explain and not args.json: print("\n".join(result.get("blockers", []) + result.get("warnings", [])))
        return _print_result(result, args.json, 0 if result.get("eligible", False) else 2)
    if args.command == "update":
        if args.all:
            coordinator = MultiUpdateCoordinator(inventory, records, root)
            if args.confirm:
                preview = coordinator.plan(include_optional=args.include_optional)
                print(f"Coordinated update authorization summary: installations={preview.get('installation_order')}; eligible={preview.get('eligible')}; blockers={len(preview.get('blockers', []))}", file=sys.stderr)
            result = coordinator.update_all(confirm=args.confirm, include_optional=args.include_optional)
            return _print_result(result, args.json, 0 if result.get("updated") or result.get("dry_run") else 2)
        if not args.installation_id: return _print_result({"error": "installation_id or --all is required"}, args.json, 2)
        if args.confirm:
            preview = updater.plan(args.installation_id, include_optional=args.include_optional)
            print(f"Update authorization summary: {preview.get('current_component_id')} {preview.get('current_version')} -> {preview.get('target_component_id')} {preview.get('target_version')}; eligible={preview.get('eligible')}; files={len(preview.get('file_changes', []))}; backup_required={preview.get('backup_required')}", file=sys.stderr)
        result = updater.update(args.installation_id, confirm=args.confirm, include_optional=args.include_optional)
        return _print_result(result, args.json, 0 if result.get("updated") or result.get("dry_run") else 2)
    if args.command == "rollback":
        manager = RollbackEngine(inventory, records, root)
        result = manager.rollback(args.installation_id, args.backup, confirm=args.confirm)
        return _print_result(result, args.json, 0 if result.get("rolled_back") or result.get("dry_run") else 2)
    if args.command == "update-status":
        row = inventory.coordinated(args.transaction_id)
        return _print_result(row or {"error": "coordinated transaction not found"}, args.json, 0 if row else 1)
    if args.command == "update-recover":
        lifecycle = UpdateRecovery(inventory, records, root).reconcile()
        coordinated = MultiUpdateCoordinator(inventory, records, root).recover_pending()
        return _print_result({"reconciliation": lifecycle, "coordinated": coordinated}, args.json, 2 if any(item.get("status") == "RECOVERY_REQUIRED" for item in coordinated) else 0)
    raise ValueError("unsupported update command")


def main(argv=None):
    global _QUIET
    args = _parser().parse_args(argv)
    _QUIET = bool(args.quiet)
    logger = logging.getLogger("uaw")
    try:
        if args.command in {"config", "init"}: return _config_command(args)
        if args.command == "completions":
            if args.json: return _print_result({"shell": args.shell, "script": SCRIPTS[args.shell]}, True, 0)
            print(SCRIPTS[args.shell]); return 0
        try:
            cfg = load_config(cli={"root": args.root, "non_interactive": args.non_interactive if args.non_interactive else None, "color": False if args.no_color else None, "structured_logging": True if args.log_json else None})
        except ConfigurationError:
            if args.command != "doctor": raise
            cfg = dict(DEFAULTS)
            if args.root is not None: cfg["root"] = args.root
        args.root = cfg.get("root") or "."
        if cfg.get("database_path") and not os.environ.get("UAW_DATABASE_PATH"): os.environ["UAW_DATABASE_PATH"] = cfg["database_path"]
        level = "DEBUG" if args.debug else "INFO" if args.verbose else "WARNING" if args.quiet else cfg["log_level"]
        logger = configure_logging(level=level, structured=cfg["structured_logging"], path=cfg.get("log_file"))
        logger.info("command started", extra={"command": args.command, "installation_id": getattr(args, "installation_id", None)})
        if args.command == "doctor":
            result = doctor(args.root)
            adapter = RegistryAdapter(args.root)
            try:
                adapter.load(deep_validate=True)
                result["registry"].update({"readable": True, "version": adapter.catalog.get("registry_version"), "records": len(adapter.records), "valid": True})
                result["findings"].append({"check_id": "registry.integrity", "result": "PASS", "explanation": f"Loaded and deep-validated {len(adapter.records)} records; schema/catalog version {adapter.catalog.get('registry_version')}.", "remediation": None})
            except RegistryError as exc:
                result["registry"].update({"valid": False, "error": str(exc)})
                result["findings"].append({"check_id": "registry.integrity", "result": "FAIL", "explanation": str(exc), "remediation": "Review registry diagnostics and preserve current catalog files before repair."})
            if any(item["result"] == "FAIL" for item in result["findings"]): result["status"] = "FAIL"
            elif any(item["result"] == "WARNING" for item in result["findings"]): result["status"] = "WARNING"
            print(render(redact(result), args.json)); return int(ExitCode.REGISTRY_INTEGRITY) if not result["registry"].get("valid") else 0
        if args.command in {"locate", "uninstall", "history", "orphans", "recover"} or (args.command == "list" and args.installations) or (args.command == "info" and args.component_id.startswith("uaw-install:")) or (args.command == "verify" and (args.installation_id or args.all)):
            return _run_inventory_cli(args)
        if args.command in {"backups", "backup-info", "update-history", "update-status"}:
            return _run_update_cli(args, InstallationRepository.default(), [], args.root)
        adapter = RegistryAdapter(args.root)
        records = adapter.load(deep_validate=args.command in {"verify", "install"})
        if args.command == "orchestrator":
            if args.orchestrator_command == "agents":
                if args.offset < 0 or args.limit < 1: raise ValueError("--offset must be >= 0 and --limit must be > 0")
                agents = RegistryDiscovery(records).discover()
                rows = [model_dict(item) for item in agents[args.offset:args.offset + args.limit]]
                return _print_result({"total": len(agents), "offset": args.offset, "limit": args.limit, "results": rows}, args.json, 0)
            store = SqliteWorkflowStore(InstallationRepository.default().database)
            if args.orchestrator_command == "status":
                workflow = store.load(args.workflow_id)
                return _print_result(model_dict(workflow), args.json, 0)
            planned = Orchestrator(records, workflow_store=store).plan(args.request)
            result = {"workflow": model_dict(planned.workflow), "discovered_agent_count": len(planned.discovered_agents), "selection_performed": planned.selection_performed, "execution_performed": planned.execution_performed}
            return _print_result(result, args.json, 0)
        if args.command == "browse": return _print_result({"results": list_categories(records, args.category)}, args.json, 0)
        if args.command in {"updates", "update-info", "update-plan", "update", "rollback", "update-recover"}:
            return _run_update_cli(args, InstallationRepository.default(), records, args.root)
        if args.command in {"security", "compatibility", "policy"}:
            selector = getattr(args, "component_id", None)
            if args.command == "security" and args.security_command == "scan":
                if bool(selector) == bool(args.category): raise ValueError("security scan requires exactly one component ID or --category")
                if selector and args.limit is not None: raise ValueError("--limit applies only to category scans")
            matches = [row for row in records if selector in {row.get("id"), row.get("logical_id"), row.get("name")}] if selector else []
            if args.command == "security" and args.security_command == "scan" and args.category:
                selected_records = [row for row in records if row.get("type") == args.category or row.get("category") == args.category]
                if args.limit is not None:
                    if args.limit < 1: raise ValueError("--limit must be positive")
                    selected_records = selected_records[:args.limit]
                if not selected_records: return _print_result({"error": "no components match the requested category", "category": args.category}, args.json, 1)
                scanner = SecurityScanner(args.root)
                def progress(done, total, ident):
                    if done == total or done % 100 == 0: print(f"Static scan progress: {done}/{total} ({ident})", file=sys.stderr)
                result = {"category": args.category, "total": len(selected_records), "results": scanner.scan_many(selected_records, progress=progress)}
                return _print_result(result, args.json, 0)
            if len(matches) != 1:
                return _print_result({"error": "component not found" if not matches else "component identifier is ambiguous", "matching_ids": [row.get("id") for row in matches]}, args.json, 1)
            record = matches[0]
            if args.command == "compatibility":
                result = assess_compatibility(record, args.root, target_os=args.os, target_ai_platform=args.platform)
                return _print_result(result, args.json, 0)
            assessment = assess_component(record, args.root)
            if args.command == "security" and args.security_command == "scan":
                result = {**assessment["scan"], "findings": assessment["findings"]}
            elif args.command == "security" and args.security_command == "report":
                report = build_report(assessment, adapter.catalog.get("registry_version"))
                if args.json: return _print_result(report, True, 0)
                print(render_markdown(report)); return 0
            elif args.command == "policy": result = assessment["security"]
            else:
                result = assessment
            return _print_result(result, args.json, 0)
        if args.command == "verify":
            if args.installation_id and args.all: raise ValueError("choose one installation ID or --all")
            if args.installation_id or args.all:
                inventory = InstallationRepository.default()
                result = verify_all(inventory) if args.all else verify_installation(inventory, args.installation_id)
                code = 0 if args.all or result.get("status") != "UNVERIFIABLE" else 1
            else: result, code = {"valid": True, "registry_version": adapter.catalog.get("registry_version"), "records": len(records), "category_counts": adapter.catalog.get("component_counts"), "diagnostics": []}, 0
        elif args.command == "search":
            if args.offset < 0 or args.limit < 1: raise ValueError("--offset must be >= 0 and --limit must be > 0")
            rows = search(records, args.query or "", category=args.category, author=args.author, source=args.source, platform=args.platform, security_status=args.security_status)
            result = _page(rows, args.offset, args.limit); code = 0
        elif args.command == "list":
            if args.installations:
                rows = InstallationRepository.default().list_installations(category=args.category, scope=args.scope, platform=args.platform, status=args.status, search=args.search)
            else:
                if args.scope or args.platform or args.status or args.search: raise ValueError("installation filters require --installations")
                rows = list_categories(records, args.category)
            result, code = _page(rows, args.offset, args.limit), 0
        elif args.command == "stats": result, code = statistics(records), 0
        elif args.command == "info":
            if args.component_id.startswith("uaw-install:"):
                installation = InstallationRepository.default().get_installation(args.component_id)
                result, code = (installation, 0) if installation else ({"error": "installation not found"}, 1)
                print(render(result, args.json)); return code
            found = [r for r in records if args.component_id in {r.get("id"), r.get("logical_id"), r.get("name")}]
            result, code = (found[0], 0) if len(found) == 1 else ({"error": "component not found" if not found else "component identifier is ambiguous", "matching_ids": [r.get("id") for r in found]}, 1)
        elif args.command == "install":
            if args.confirm and args.dry_run: raise ValueError("--confirm and --dry-run cannot be used together")
            engine = InstallationEngine(args.root, records, registry_version=adapter.catalog.get("registry_version"))
            options = {"scope": args.scope, "destination": args.destination, "target_platform": args.platform, "conflict_policy": args.conflict_policy, "include_optional": args.include_optional, "category": args.category, "version_constraint": args.version, "selected_id": args.select}
            if args.confirm:
                preview = engine.install(args.component_id, **options, dry_run=True)
                conflicts = ", ".join(f"{item.get('component_id')}={item.get('install_status')}" for item in preview.get("components", []) if item.get("install_status") != "INSTALL") or "none"
                security_states = ", ".join(f"{item.get('component_id')}={item.get('security', {}).get('state')}" for item in preview.get("components", []))
                print(f"Preflight authorization summary: {preview.get('component_name')} [{preview.get('component_id')}]; destinations={', '.join(sorted(set(preview.get('destinations', {}).values())))}; files={sum(len(component.get('files', [])) for component in preview.get('components', []))}; security={security_states}; conflicts={conflicts}; conflict_policy={args.conflict_policy}", file=sys.stderr)
                def copy_progress(size, source):
                    print(f"Copied {size} bytes from one verified source file.", file=sys.stderr)
                result = engine.install(args.component_id, **options, dry_run=False, authorized=True, progress=copy_progress)
            else:
                result = engine.install(args.component_id, **options, dry_run=True)
            if not args.json:
                print(f"Component: {result.get('component_name')} [{result.get('component_id')}]")
                print("Destinations: " + ", ".join(sorted(set(result.get("destinations", {}).values()))))
                print("Files: " + str(sum(len(component.get("files", [])) for component in result.get("components", []))))
                print("State: " + result.get("state", "UNKNOWN"))
                print("Execution eligible: false")
                if result.get("state") == "DRY_RUN": print("No files were written. Use --confirm to authorize installation.")
                else: print("Installation completed; components were not executed or activated.")
                print(render(result, False)); return 0
            code = 0
        elif args.command == "locate":
            inventory = InstallationRepository.default()
            installation = inventory.get_installation(args.installation_id)
            if not installation:
                result, code = {"error": "installation not found", "installation_id": args.installation_id}, 1
            else:
                check = verify_installation(inventory, args.installation_id, persist=False)
                result, code = {"installation_id": args.installation_id, "component_id": installation["component_id"], "destination": installation["destination_path"], "exists": Path(installation["destination_path"]).is_dir(), "verification_status": check["status"], "warnings": check.get("warnings", [])}, 0
        elif args.command == "uninstall":
            manager = Uninstaller(InstallationRepository.default())
            if args.confirm:
                preview = manager.uninstall(args.installation_id)
                counts = preview.get("counts", {})
                print(f"Uninstall authorization summary: {preview.get('component_name')} [{preview.get('component_id')}]; destination={preview.get('destination')}; tracked={counts.get('tracked', 0)}; verified={counts.get('verified', 0)}; modified={counts.get('modified', 0)}; missing={counts.get('missing', 0)}; untracked={counts.get('untracked', 0)}; eligible={counts.get('eligible_for_removal', 0)}; allowed={preview.get('eligible')}", file=sys.stderr)
                result = manager.uninstall(args.installation_id, confirm=True)
            else: result = manager.uninstall(args.installation_id)
            code = 0 if result.get("eligible", True) else 2
        elif args.command == "history":
            if args.limit < 1: raise ValueError("--limit must be positive")
            result, code = {"transactions": InstallationRepository.default().history(limit=args.limit)}, 0
        elif args.command == "orphans":
            result, code = find_orphans(InstallationRepository.default()), 0
        elif args.command == "recover":
            result, code = {"reconciliation": RecoveryManager(InstallationRepository.default()).reconcile()}, 0
        elif args.command == "plan":
            result = create_plan(records, args.component_id, args.root, registry_version=adapter.catalog.get("registry_version"), target_platform=args.platform, include_optional=args.include_optional, destination=args.destination, scope=args.scope, source_preference=args.source_preference, category=args.category, version_constraint=args.version, selected_id=args.select)
            code = 1 if result.get("resolution", {}).get("status") != "resolved" else 0
            if args.json:
                if args.tree: result = {"manifest": result, "tree": _tree(result.get("dependency_graph", {}))}
                print(render(result, True)); return code
            if args.tree: print(_tree(result.get("dependency_graph", {})) + "\n\n" + result.get("explanation", ""))
            else: print(result.get("explanation", ""))
            return code
        else: raise ValueError(f"unsupported command: {args.command}")
        print(render(result, args.json)); return code
    except (RegistryError, InstallationError, ValueError, OSError) as exc:
        code = int(for_exception(exc))
        payload = {"error": str(exc), "exit_code": code}
        transaction = getattr(exc, "transaction", None)
        if transaction is not None:
            payload["transaction"] = {"transaction_id": transaction.id, "state": transaction.state, "state_history": transaction.history}
        if isinstance(exc, RegistryError): payload["diagnostics"] = exc.diagnostics
        logger.error("command failed: %s", str(exc), extra={"command": getattr(args, "command", None), "transaction_id": transaction.id if transaction is not None else None, "installation_id": getattr(args, "installation_id", None)})
        print(render(redact(payload), getattr(args, "json", False)), file=sys.stderr)
        return code


def _tree(graph):
    nodes = {node["component_id"]: node for node in graph.get("nodes", [])}
    adjacency = {}
    for edge in graph.get("edges", []): adjacency.setdefault(edge["from"], []).append(edge["to"])
    roots = [graph.get("root_id")] if graph.get("root_id") in nodes else [ident for ident in nodes if not any(ident in children for children in adjacency.values())]
    lines = []
    def walk(ident, prefix, seen):
        node = nodes.get(ident, {}); lines.append(f"{prefix}{node.get('name', ident)} [{ident}]")
        if ident in seen: lines.append(f"{prefix}  (cycle already shown)"); return
        children = sorted(set(adjacency.get(ident, [])))
        for child in children: walk(child, prefix + "  ", seen | {ident})
    for root_id in sorted(x for x in roots if x): walk(root_id, "", set())
    return "\n".join(lines) or "No resolved dependency nodes."


if __name__ == "__main__":
    raise SystemExit(main())
