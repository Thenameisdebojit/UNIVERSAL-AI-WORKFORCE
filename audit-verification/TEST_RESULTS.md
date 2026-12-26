# Test results

- `python -m unittest discover -s tests -v`: **18 passed, 0 failed**.
- `python -m compileall -q auditor tests`: **passed**.

The suite covers marketplace and loop discovery false positives, nested IDs, supporting-file-aware duplicate claims, deterministic similarity output, Markdown security examples, licence filename variants and non-inferred ancestor licences, integrity, validation and catalogue mapping.
