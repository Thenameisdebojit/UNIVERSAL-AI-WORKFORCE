<!-- nextshift:start -->
## Session handover (nextshift)
This project is worked on across many sessions that can be cut off at any time (usage limits, compaction, closed terminal).
- At the start of every session: read `.nextshift/STATE.md` and the last entries of `.nextshift/LOG.md`, then continue with the first open item under "Next". Do not re-plan without a reason.
- Checkpoint often: after each finished step, before long operations, and whenever a limit may be near. Update `STATE.md` (now / next in order / blockers) and append to `LOG.md`.
- Record every non-obvious decision with its reason in `.nextshift/DECISIONS.md`.
<!-- nextshift:end -->
