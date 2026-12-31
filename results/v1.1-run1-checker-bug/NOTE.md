# v1.1 run 1: do not use the citation figures

This run (31 Dec 2026) used a citation checker with a bug. Models cite sections as
"Heading (POL-xxxxxx)", exactly as the retrieved excerpts show them, and the checker did not
strip the policy suffix. Header lines under an SA "Schedule" section were also not quotable.
Valid citations were therefore marked as failures, which also triggered extra escalations.

The fix is in `claims_poc/citations.py`. The valid v1.1 results are in `results/v1.1/`.
This folder is kept only as a record.
