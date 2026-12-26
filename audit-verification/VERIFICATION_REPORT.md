# Phase 1 independent verification

## Status summary

| Category | Status | Evidence |
|---|---|---|
| Component counts | **FAIL** | Original report count 16,662 included marketplace indexes, broad loop-keyword matches, and structurally unverified JSON. Corrected structurally verified lower bound: 16,425. |
| Duplicate findings | **NEEDS REVIEW** | 1,115 confirmed single-file duplicate groups, 2,356 primary-file matches with support trees unverified, 34 id collisions, and 2,127 similarity candidates. |
| Security findings | **NEEDS REVIEW** | 12,796 recomputed pattern hits; Markdown operational examples are informational. No active credential was validated. |
| Licensing | **NEEDS REVIEW** | 2,764 explicit declarations, 134 attached licence files, 13,585 unknown; 15,941 ancestor licence candidates are recorded without assuming inheritance. |
| Catalogue retrieval | **PASS** | Complete 2,176-entry snapshot retrieved; SHA-256 matches the live version endpoint. |
| Catalogue component mapping | **NEEDS REVIEW** | 1,061 exact local id matches. Content hashes are not treated as comparable. |
| Automated tests | **PASS** | 18 passed, 0 failed. See TEST_RESULTS.md. |

## Corrected verified physical definitions

The original scan contained 16,662 records. Updated discovery found 16,483 candidates. The structurally verified lower bound is **16,425**, with **58** candidates retained separately for review. This counts physical definitions, including duplicate copies in company and plugin collections; it is not a unique-component count.

| Type | Verified definitions |
|---|---:|
| agents | 2144 |
| commands | 2416 |
| hooks | 219 |
| mcps | 220 |
| mods | 59 |
| plugins | 1288 |
| settings | 95 |
| skills | 9984 |
| loops | 0 |

A total of **179** original candidates were removed from the corrected candidate set: 35 `marketplace.json` collection indexes misclassified as plugins and 144 filename/path keyword matches misclassified as autonomous loops. The 58 remaining unverified candidates are agent JSON (33), command JSON (1), hook JSON with no recognized hook shape (21), MCP JSON with no recognized MCP shape (2), and an invalid plugin manifest (1).

## Duplicate verification

The original **3,513** ?exact? groups comprised **3,479** equal primary-file hash groups and **34** repeated-id groups. Of the equal-primary groups, **1,115** have no supporting files and are confirmed byte-identical single-file definitions. The other **2,356** include supporting files; the original inventory did not store their hashes. For those, relative support paths match in **2,324** groups and differ in **32**. Matching paths alone do not prove matching contents.

The corrected scan reports **34** component-id collisions and **2,127** potentially similar groups. Similarity results are deterministic after sorting but capped and not exhaustive. The evidence does not establish different versions for any group; version history needs review.

## Scope

All checks were static. No imported code, hook, MCP command, or script was executed. No existing component was modified. The original Phase 1 reports remain untouched.
