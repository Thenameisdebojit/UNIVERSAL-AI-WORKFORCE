# Phase 3.7 filesystem testing

Filesystem tests use temporary directories and actual file operations. Coverage includes path traversal, file and directory symlinks, Windows junctions, and destination validation. `is_reparse_point` checks `Path.is_symlink`, `Path.is_junction` where available, and Windows `FILE_ATTRIBUTE_REPARSE_POINT` for supported Python versions.

Run locally:

```powershell
python -m unittest tests.test_uaw_phase3_7_filesystem -v
```

On this Windows host, junction coverage passed. File and directory symlink tests were skipped because the account could not create symlinks (`WinError 1314`). Linux/macOS behavior must be established by CI; no CI execution result is claimed here.
