# Security verification

**Status: NEEDS REVIEW.** The scanner is a pattern detector, not a credential validator or proof of execution. No source excerpts or credential values are included. Imported scripts were not executed.

- Recomputed static findings: 12796
- Severity totals after treating operational patterns in Markdown as informational: {'INFORMATIONAL': 10043, 'HIGH': 1631, 'CRITICAL': 37, 'MEDIUM': 1085}
- Potential credential pattern hits: 37; none were verified as active credentials.
- Markdown-context pattern hits (including command examples): 4981; these are not evidence that code ran.
- Pattern counts by severity and code: `{'INFORMATIONAL:SHELL_EXECUTION': 292, 'INFORMATIONAL:DESTRUCTIVE_FILESYSTEM': 275, 'INFORMATIONAL:NETWORK_OPERATION': 4358, 'INFORMATIONAL:SUSPICIOUS_DOWNLOAD_EXECUTE': 39, 'HIGH:DESTRUCTIVE_FILESYSTEM': 291, 'HIGH:SHELL_EXECUTION': 1327, 'CRITICAL:POSSIBLE_SECRET': 37, 'MEDIUM:NETWORK_OPERATION': 1068, 'MEDIUM:SUSPICIOUS_DOWNLOAD_EXECUTE': 17, 'INFORMATIONAL:EXECUTABLE_SOURCE': 5079, 'HIGH:PRIVATE_KEY': 13}`

The original CRITICAL/HIGH totals overstate operational risk because the initial analyzer classified examples and prose in Markdown at the same severity as executable source. Confirmed exposed credentials: **0 established by this audit**; potential exposure remains unresolved and no secret values are reproduced.
