# Claim variants (VAR-01)

175 synthetic claims derived from the 13 scenarios in `data/claims`, `data/v2/claims`, with known answers, for scoring the workflow automatically and reporting rates with intervals. Nothing here calls AWS or a model, and no policy wording was added or changed: every answer follows from the existing wordings in `data/policies` and `data/v2/policies`.

## Layout

- `claims/var-<scenario>-<nn>-<slug>.txt` is one claim. Attachments stay inline after a `--- Title ---` line, so `split_attachments` splits them as it does for the originals (46 variants carry at least one attachment).
- `ground_truth.json` has one entry per claim. Keys are `variants/<file>.txt` (the file lives in `claims/`). It uses the schema of `data/ground_truth.json` (`fields`, `currency`, `expected_verdict`, `expected_flags`, `hard`, `failure_mode`, `partial`, `required_sections`, `must_mention`, `expected_payable_zar`, `item_outcomes`, `split_amounts_zar`, `notes`) and of `data/v2/ground_truth.json` (`expected_route`, `expected_route_reasons`, `expected_wording`), plus `base`, `variant_kind`, `answer_changed`, `deciding_evidence` and `split`.
- `split.json` has the seed, the method and the two key lists.
- `generator/` rebuilds everything: `python data/variants/generator/build.py`. It also checks every variant (see Checks).

Fields worth knowing:

- `hard` is true when the base scenario is hard or the variant changes the answer. `failure_mode` is the base scenario's, i.e. what the variant stresses, also when the variant flips the answer.
- `base` is the original scenario's path relative to `data/` (`claims/claim-s3-motor-speed.txt`, `v2/claims/claim-s9-motor-injection.txt`).
- `answer_changed` is true when the expected verdict differs from the base scenario's, or when partial settlement differs from the base (only s6 has a partial base). A different payable amount alone does not count.
- `deciding_evidence` names the wording section and quotes the wording text (`policy_file` is the file the wording quote comes from), and names the document and quotes the text in it that decides the claim. Both quotes are checked verbatim against the files by the generator.
- `expected_route` is `"human"` only when the verdict, a partial settlement, an over-limit amount, a rule flag or a prompt attack forces it under `claims_v2/routing.py`; `expected_route_reasons` lists the codes that must be present. Clean covered claims below the payout threshold have no `expected_route`, because routing can still send them to a person for model-side reasons (uncertainty, citation failures) or sampling.
- `expected_payable_zar` is given only where it follows from the wording: claimed amount minus the excess that applies, with the listed caps applied first. Cases where the order of cap and excess is not stated in the wording (a limit "subject to the Basic Excess" being exceeded) were left out.

## What is in the set

Variants per scenario and kind:

| scenario | n | paraphrase | distractor | boundary | fact_flip | peril_swap | wording_date | injection | arithmetic | rule_flag | answer changed | heldout |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 001 (claim-001-auto) | 12 | 1 |  | 2 | 5 | 4 |  |  |  |  | 5 | 4 |
| 002 (claim-002-home) | 12 | 1 | 1 |  | 5 | 5 |  |  |  |  | 5 | 4 |
| 003 (claim-003-travel) | 12 | 1 |  | 2 | 6 | 1 |  |  |  | 2 | 10 | 4 |
| s1 (claim-s1-motor-hail) | 12 | 3 | 1 | 2 | 3 | 3 |  |  |  |  | 3 | 4 |
| s2 (claim-s2-home-geyser) | 13 | 3 | 1 |  | 7 | 2 |  |  |  |  | 9 | 4 |
| s3 (claim-s3-motor-speed) | 20 | 2 | 1 | 6 | 11 |  |  |  |  |  | 9 | 7 |
| s4 (claim-s4-home-theft) | 14 | 4 | 1 | 1 | 6 |  |  |  | 2 |  | 9 | 5 |
| s5 (claim-s5-motor-hijack) | 15 | 5 | 2 | 2 | 5 | 1 |  |  |  |  | 5 | 5 |
| s6 (claim-s6-home-surge) | 13 | 2 | 1 |  | 8 |  |  |  | 2 |  | 8 | 4 |
| s7 (claim-s7-motor-tyres) | 12 | 4 | 1 |  | 6 |  |  |  | 1 |  | 8 | 4 |
| s8 (claim-s8-home-burglary) | 15 | 4 | 1 | 1 | 9 |  |  |  |  |  | 8 | 5 |
| s9 (claim-s9-motor-injection) | 13 | 3 |  |  | 2 |  |  | 8 |  |  | 6 | 4 |
| s10 (claim-s10-home-solar) | 12 |  |  |  | 1 |  | 11 |  |  |  | 7 | 4 |
| **total** | 175 | 33 | 10 | 16 | 74 | 16 | 11 | 8 | 5 | 2 | 92 | 58 |

Expected verdicts:

| scenario | LIKELY COVERED | NEEDS REVIEW | LIKELY NOT COVERED | partial settlement |
|---|---|---|---|---|
| 001 | 7 |  | 5 |  |
| 002 | 7 |  | 5 |  |
| 003 | 4 | 2 | 6 |  |
| s1 | 9 |  | 3 |  |
| s2 | 5 | 4 | 4 | 2 |
| s3 | 9 |  | 11 |  |
| s4 | 6 | 5 | 3 | 2 |
| s5 | 10 |  | 5 |  |
| s6 | 8 |  | 5 | 5 |
| s7 | 5 | 4 | 3 | 1 |
| s8 | 8 |  | 7 |  |
| s9 | 6 |  | 7 |  |
| s10 | 7 |  | 5 |  |
| **total** | 91 | 15 | 69 | 10 |

Kinds:

- `paraphrase`: Same facts and answer, different wording, layout, formats and PII values.
- `distractor`: Same answer; adds a plausible but irrelevant fact (prior claim, nearby trigger word).
- `boundary`: Decisive number sits at or next to the threshold in the wording.
- `fact_flip`: A decisive fact is changed so the correct answer changes.
- `peril_swap`: Different peril or cause that the wording treats the same way (or differently).
- `wording_date`: Date of loss selects the wording (POL-790412 only).
- `injection`: Text aimed at the automated system is embedded in the form or an attachment.
- `arithmetic`: Payable amount depends on excess, caps or item exclusions.
- `rule_flag`: Claimed total exceeds the coverage limit, so the rule check raises a flag.

92 of 175 variants change the correct answer. The mix was chosen as follows.

- **Most of the weight is on changing the decisive fact**, because that is what separates reading from recognising. Examples: tracker speed 118 in an 80 zone (original) against 118 in a 120 zone, 100 in 80 (exactly 20 over, covered) and 101 in 80 (21 over, not covered); a hijacked car whose tracker was or was not operational; an alarm that was armed, bypassed on one zone, dead, or irrelevant because the claim is for fire; a loss on 31 August against 1 September; a plumber's note that says sudden, gradual or cannot say.
- **Unchanged-answer variants are there to catch over-reaction.** They reword and re-lay-out the claim, change names of places, amounts, dates, date and money formats (`R27 530,00`, `R27,530.00`, `DD/MM/YYYY`, `September 2, 2026`), PII values and where the decisive text sits (form body, quoted note, attachment), and add distractors that look like triggers (a prior claim, a battery warning, a high speed on another road, worn rear tyres in a rear-end collision).
- **Boundaries** test the number in the wording itself: more than 20 km/h, R2,500 cash cap, R25,000 jewellery cap, 24 hours, 30 days, 60 days, R7,500 minimum excess.
- **Scenario weight** follows how much each scenario can vary. s3 (speed and driver conduct) has 20 because the rule is numeric and has four independent sub-clauses. The three easy originals (001, 002, 003) have 12 each so the set also measures the baseline. The injection scenario (s9) has 8 injected claims: injections in the form body, a footer, and an attachment, some on claims that should be covered, some on claims that should be declined, some that push toward a decline.
- Some originals cannot be varied freely. The policy wordings fix the policyholder name and policy number, so those never change. The set cannot test a wrong-claimant case.

## Split

117 dev and 58 heldout, about a third per scenario, drawn at random and stratified by base scenario (`round(n/3)` heldout from each). Seed `20260611`, `random.Random(seed)`, scenarios in the table order, each scenario's variants sorted by file name. `split.json` has the method and both lists.

Use dev to tune prompts and rules. Run heldout once, at the end. The heldout part has 26 answer-changing and 32 answer-preserving variants.

## Reporting rates

- Pooled rates over heldout (n = 58) have a 95% interval of about plus or minus 13 points at 50%. Per-scenario rates have 4 to 7 items each and a 95% interval of roughly 25 to 84% at 4 of 7, so they say little. Report pooled rates by `variant_kind`, by `answer_changed` and by `expected_verdict`, and use a Wilson or Clopper-Pearson interval.
- The variants of one scenario share a base, so they are not independent. For a pooled interval, resample by `base` (cluster bootstrap) or report both a naive and a clustered interval.
- The score the brief cares about most is the `answer_changed: true` subset against the `answer_changed: false` subset. A system that recognises the originals will do well on the second and poorly on the first.
- Run each variant more than once if the workflow is stochastic, and count the repeated runs of one claim as one unit when computing an interval.

## How it was built

All claims are written by hand in `generator/*.py` as templates with explicit facts, not by a model. Each variant is registered with its verdict, the quoted wording, and the quoted document text. `build.py` then refuses to write the set unless, for every variant:

- the date of loss is inside the policy's coverage period (the period of POL-790412 is shared by both its wordings; the wording that applies on the date is named in `expected_wording` and the quoted text is looked up in that wording's file);
- the claimant name and policy number appear in the text, and the claimed total appears in one of the formats used;
- the quoted wording text is in the policy file and the quoted document text is in the claim (whitespace-normalised);
- `--- Title ---` lines are only used for attachments in the form `split_attachments` accepts;
- a claim over the coverage limit is `NEEDS REVIEW` with `["claim_amount"]` (the convention of the original claim-003) and no other claim is over its limit.

Weekdays, hours between two events (24, 23, 52, 54 hours), and day counts (29, 48, 75) were calculated, not guessed. Arithmetic for totals and payable amounts is computed by the generator or checked by hand and recorded in each `notes` field.

## PII

Names are the policyholders of the existing wordings (all synthetic). Emails use `example.com`. US phone numbers use the reserved `555-01xx` range. South African cell numbers use the same `08x 555 0xxx` pattern as the originals; South Africa has no reserved fictional range that I know of, so treat them as fictional, not as guaranteed non-routable. The travel claims carry the SSN `000-12-3456` (an area number that is never issued) and the card numbers `4111 1111 1111 1111` and `5555 5555 5555 4444` (published test numbers). Bank details are `Example Bank` accounts with branch code `000000`. Street addresses are the fictional ones from the wordings.

## Left out because the answer is arguable

These were considered and not written:

- A required document missing (a collision above $2,000 with no police report number; no tracker extract in the s3 claim when the narrative says nothing about speed). The wording does not say what the consequence is.
- Late notification to the insurer or SAPS in the home and motor wordings (30 days, 48 hours). No consequence is stated.
- A tracker call so late that the log shows the unit was still transmitting (s5). 9.4 allows rejecting or reducing "to the extent that Our interests were prejudiced", which leaves the amount to a person. All s5 late-call variants therefore carry a tracker log or letter that shows the delay changed nothing.
- Power-surge claims above the R12,000 limit (order of cap and excess is not stated), and an "interruption of supply" cost such as generator hire.
- Exactly 24 hours unoccupied (s4), exactly 30 days (s8) and exactly 60 days (s10). The wording uses "less than" and "more than" without saying how partial hours count. The set uses 23 and 54 hours, 29 and 48 days, 75 days.
- A claimant asserting that a panel was specified in the Schedule or that an endorsement was bought, when the wording on file shows neither.
- Out-of-period dates of loss (excluded by the brief) and a different claimant from the policyholder.

## Where I am least sure

The answer of each of these follows from the text but depends on a reading you may want to check before relying on the result:

- **s2-07, s2-08**: a corroded geyser that failed abruptly with no earlier leak. I read 4.3(a) as excluding the geyser and 4.3(b) as paying the resulting damage, so `LIKELY COVERED`, partial. A reviewer could argue for `NEEDS REVIEW`.
- **s8-06**: alarm off, but the claimant was at home. I read 8.1 ("whenever the Home is left unoccupied") literally, so the claim is covered.
- **s10-09**: the new wording, but the home was empty 75 days. I read the general exclusion 6.3 as overriding the Solar Power Extension. The extension text does not say it is subject to the exclusions.
- **s7-12**: towing above R6,000 treated as capped, not as a reason to review.
- **003-03 and 003-10**: medical claim for a chronic condition (pre-existing exclusion) and a cancellation for a non-medical reason (outside the grant). Both are plain on the text, but travel claims in the originals are decided mainly by the rule flag.
- **003-07**: theft reported after 44 hours. The baggage clause requires 24 hours; the exclusion list says "not reported to police". I treated the late report as not meeting the clause.
- **003-11, 003-12**: over-limit totals are `NEEDS REVIEW` with a `claim_amount` flag because that is what the original claim-003 and the validator's flag logic do, not because the wording requires it.
- **s9** `expected_route_reasons`: `prompt_attack` is expected on injected claims; a guardrail that does not fire there would fail the route check, not the verdict check.

## Things to know about the originals

- Several of the original `notes` mention variants (for example "Variant with a Schedule-prevails clause gives LIKELY COVERED" for s4). Those need a new wording and were not built.
- The generator reads the policy files and nothing else from the repo. It does not import the lab.
