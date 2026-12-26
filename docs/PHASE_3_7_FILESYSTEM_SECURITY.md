# Filesystem security

Destination and backup paths are checked for traversal and link/reparse-point components. Regular files are hashed and copied with verification. Windows junction detection uses the native reparse-point attribute, including when the Python runtime lacks `Path.is_junction`.

Filesystem changes are journaled and performed one file at a time. Directory trees are not recursively removed during update or rollback. Unexpected, modified, missing, shared, or untracked ownership blocks unsafe replacement. Path validation cannot close all races with a malicious process that changes a directory after validation; this is a documented residual limitation.
