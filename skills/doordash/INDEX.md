# DoorDash skills inventory

The catalog listed five DoorDash skills when checked on 2026-12-16. All files from each skill folder are preserved unchanged.

- Catalog source: https://github.com/davila7/claude-code-templates
- Catalog commit: 744d10fc89807f522da9a49f6f4c7a61f5f96afd
- Category Git tree: 1442953287ba251dc5036ea52c5f922a6a15c7f3
- `LICENSE` is the catalog repository root license.
- `SOURCE-MANIFEST.json` records source Git blob SHA-1 values.
- Files were checked for completeness and byte-level identity, not audited for security or executed.

## Important dependencies and limits

- The skills are community-built and require DoorDash CLI (`dd-cli`). The playbooks skill describes the CLI as macOS Apple Silicon and waitlist-gated.
- Some skills refer to separate hook and command components. They are outside the requested skills category and are not bundled. Spend Guard says enforcement requires its wrapper and companion hook, not just the skill.
- Allergy Shield uses heuristic matching and is not medical-grade. Its instructions note missing ingredient and cross-contamination information; the human checkout page is the final review.
- Spend Guard evaluates pre-fee subtotals; fees, tips, and taxes are not included.

| Skill folder | Source files | Purpose |
| --- | ---: | --- |
| [doordash-allergy-shield](doordash-allergy-shield/) | 2 | Dietary profile and heuristic allergy screening |
| [doordash-group-orders](doordash-group-orders/) | 1 | Group carts, individual attribution and cost splitting |
| [doordash-order-ledger](doordash-order-ledger/) | 1 | Query and review DoorDash CLI activity logs |
| [doordash-order-playbooks](doordash-order-playbooks/) | 1 | Save and recall named orders with cart comparison |
| [doordash-spend-guard](doordash-spend-guard/) | 2 | Budget checks via the bundled wrapper script |
