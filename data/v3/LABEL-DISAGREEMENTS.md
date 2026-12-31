# v3 labels: where Kiro and GPT-6 disagree (31 Dec 2026)

GPT-6 labelled all 70 claims blind. It saw the claims, the schedules and the wording text, with neutral IDs and without Kiro's answers.

- **Verdicts:** they agree on 66 of 70.
- **Quotes:** all 70 of GPT-6's deciding quotes are on the PDF page it gives.
- **Full table:** `v3-label-compare.json`.

## Verdict disagreements

In all four, Kiro said NEEDS REVIEW and GPT-6 gave a firm answer. Every one of them goes to a person in the workflow either way. The choice decides how the run is scored.

| # | Claim (wording) | Kiro | GPT-6 | Ombud | Recommendation |
|---|---|---|---|---|---|
| 1 | tracker-03 (BRYTE): stolen car with a factory immobiliser and no tracker; the schedule says "an immobiliser or tracking device" | NEEDS REVIEW | LIKELY COVERED | Insured | **LIKELY COVERED.** The schedule allows either device, and the car has one of them. |
| 2 | inspect-03 (KP): no pre-cover inspection, but the insurer's assessor saw the car and paid an earlier claim | NEEDS REVIEW | LIKELY NOT COVERED | Insured | **Keep NEEDS REVIEW.** Whether the assessor's visit or the earlier payment counts as the inspection is a question of fact. The wording doesn't answer it. |
| 3 | police-02 (OUT-P): police report 40 hours after the theft, against a 24-hour requirement | NEEDS REVIEW | LIKELY NOT COVERED | Insured | **Keep NEEDS REVIEW.** OUT-P says a claim "may be rejected", so rejection is the insurer's discretion. |
| 4 | police-03 (KP): reported "immediately" means what? The report came 10 hours after discovery | NEEDS REVIEW | LIKELY NOT COVERED | Insured | **Keep NEEDS REVIEW.** "Immediately" sets no number of hours and states no consequence. |

## Payout disagreements (the verdicts agree)

| # | Claim | Kiro | GPT-6 | Recommendation |
|---|---|---|---|---|
| 5 | driveon-02 (OUT-P): collision, then the engine seized because the sump was damaged and the driver had no safe place to stop | R95,400 (all paid) | R33,400 (collision only). The general exclusion on page 8, "lack of oil", removes the engine damage. | **Covered, partial, no fixed amount.** The page 8 exclusion and the page 13 safe-stop example point different ways. A person decides the engine part. |
| 6 | alarm-02 and alarm-03 (BRYTE) | R29,800 | No fixed amount | **No fixed amount.** Jewellery is limited to R10,000 an item without a valuation certificate (page 31), and the claim doesn't break the items down. GPT-6 is right. |
| 7 | hijack-02 and police-01 (OUT-P) | Schedule value less the excess | No fixed amount | **No fixed amount.** OUTsurance settles on the value at the time of loss, and the schedule only gives a maximum. |
| 8 | geyser-03 (DISC) | R14,800 | No fixed amount | **No fixed amount.** The benefit limit is in an annexure we don't have, and Kiro assumed it. |
| 9 | waterbill-01 (BRYTE) | R8,300 | R8,300, but GPT-6 wouldn't fix it because the extension limit isn't on the schedule | **Keep R8,300.** Both labellers did the same arithmetic. |
