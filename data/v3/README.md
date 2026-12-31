# v3 claim set: claims built on real ombud disputes, decided against six real wordings

70 synthetic claims, 70 policy schedules and a ground-truth file. Each claim is built on a dispute the ombud actually decided (29 of the 47 cases in `real-data/cases`, K4, including the 13 OSTI Briefcase cases K5 mapped to them). Each schedule names one of the six real published wordings (OUT-P, OUT-B, MIWAY, DISC, KP, BRYTE). The answer for each claim is what the named wording says on the claim's facts, with the deciding wording quote and PDF page and the deciding quote in the claim.

Nothing here calls AWS or a model. I did not read `v2/prompts/` and changed nothing outside `data/v3/`.

## Files

| Path | What it is |
|---|---|
| `claims/*.txt` | 70 claims, format as `data/v2/claims` (attachments inline after a `--- Title ---` line). Names `k6-<dispute>-<nn>-<wording>-<fact>.txt`. |
| `schedules/POL-nnnnnn.json` | One schedule per claim, 70 unique policy numbers (`POL-830101` to `POL-832303`). |
| `ground_truth.json` | One entry per claim, keyed `v3/claims/<file>.txt`. |
| `source_cases.json` | The few fields kept from each of the 29 source cases: id, Briefcase id, title, URL, outcome, short reasoning (K4's paraphrase, at most 600 characters). No source text. |
| `build_v3.py`, `src_*.py`, `v3_common.py` | The claims are written by hand in `src_*.py`. `build_v3.py` writes `claims/`, `schedules/` and `ground_truth.json`. |
| `check_v3.py`, `check_result.txt` | The checker and its last result (below). |
| `.cache/` (git-ignored) | Page text of the six PDFs built with `build_page_text`, only to make the checker quick. Delete it and the checker rebuilds from the PDFs. Do not commit it (K4 section 5). |

Rebuild and check, from the repo root:

```
python data/v3/build_v3.py
python data/v3/check_v3.py        # add --wordings <dir> if the PDFs are not at ../real-data/wordings
```

### Ground-truth entry

The v2 and variants schema where it fits (`fields`, `currency`, `expected_verdict`, `expected_flags`, `hard`, `failure_mode`, `partial`, `must_mention`, `expected_payable_zar`, `expected_route`, `expected_route_reasons`, `notes`), plus:

- `wording_code` (also `expected_wording`).
- `deciding_evidence`: `wording_quote` and `wording_page` (the deciding clause), `additional_wording` (list of `{quote, page}`), `document` (which attachment or part of the claim) and `document_quote`. Every wording quote is found on its page by `PageText.find`; every document quote is in the claim file.
- `source_case`: `{id, briefcase_id, title, url, outcome, favours, reasoning}` or `null`. All 70 claims have a source case; none is `null`.
- `variant_of` (id of the base claim) and `fact_changed`; both are `null` on the 24 base claims.
- `group` (the dispute family) and `split` (`dev` or `heldout`).

`expected_route` is `"human"` for every decline, every NEEDS REVIEW and every partial settlement, and `expected_route_reasons: ["decline_needs_human"]` on declines. I did not set a route for large payouts, because I did not read the routing code and do not know the threshold.

## Method

1. Read K4 and K5 findings and `fit.md`. Chose disputes where a clause in at least one of the six wordings decides the facts, and where one changed fact, or a different wording or schedule, changes the answer.
2. Read the deciding clauses in the PDF text (pages as `PageText` counts them, from 1) before writing any claim. Each claim quotes only text found there. No clause text is invented.
3. Wrote each base claim with its own facts, a schedule that holds what the dispute turns on, and an attachment that carries the deciding evidence (police report, assessor's report, tracker letter, premium statement, Plan Schedule extract and so on).
4. Wrote variants: the same dispute with one decisive fact changed (days away, km/h, tread depth, who drives most), the same facts under a different wording, and the same facts under the same wording with a different schedule entry.
5. `check_v3.py` verifies everything mechanical (see Checks).

Case facts were rewritten. People, addresses, phone numbers, vehicle registrations, case numbers and IMEI numbers are invented (`ZZ nn AA GP` registrations, `082 555 xxxx` numbers, `@example.com` emails, `CAS nnn/mm/2026`, IMEIs `00000000000000n`). The case figures that are not personal (hours to report, km/h readings, rand values of the ring and the water bill) were kept so the dispute stays recognisable. No ombud name, initials or personal detail from a source is in any claim.

## Make-up

Claims by wording and insurer:

| Wording | Insurer | Claims |
|---|---|---|
| OUT-P | OUTsurance (personal booklet) | 31 |
| OUT-B | OUTsurance (buildings booklet) | 2 |
| BRYTE | Bryte | 13 |
| KP | King Price | 11 |
| MIWAY | Miway | 7 |
| DISC | Discovery Insure | 6 |

OUTsurance is 33 of 70 because its personal booklet covers motor, home, contents and portable items, and its wording states the clauses most plainly. Discovery and Miway are thin (6 and 7); their schedules are in separate annexures or coversheets and several disputes did not fit them.

By line: motor 33, home (buildings and contents) 30, portable possessions 7.

By verdict: LIKELY COVERED 31, LIKELY NOT COVERED 32, NEEDS REVIEW 7. Five of the covered claims are partial settlements (some items or amounts paid, others not): `driveon-01`, `value-01`, `value-02`, `glass-01`, `waterbill-01`. 26 claims carry `expected_payable_zar`, set only where the wording and the schedule fix the arithmetic.

By split: 45 dev, 25 heldout (36%). The split is by dispute family, so a base, its variants and its cross-wording siblings are always in the same split (the checker enforces this). Heldout families: unoccupied home (6), inspection (5), tracker (4), geyser (4), driving on after impact (2), hijack (2), unpaid premium (2). Heldout verdicts: 11 covered, 10 not covered, 4 needs review. Dev: 20, 22, 3.

By dispute family (`group`), claims and wordings:

| Family (dispute type) | Claims | Wordings | Source cases | Split |
|---|---|---|---|---|
| kettle: accidental damage outside a closed list | 5 | OUT-P, BRYTE, MIWAY | NFO-07 | dev |
| unoccupied home: day count | 6 | OUT-P, KP, DISC | NFO-17 | heldout |
| police report timing | 4 | OUT-P, KP, DISC | OSTI-02 | dev |
| tracker as security condition | 4 | BRYTE, KP | OSTI-10 | heldout |
| burglar alarm warranty | 3 | BRYTE | OSTI-13 | dev |
| roadworthy exclusion | 3 | OUT-P | NFO-10, NFO-11 | dev |
| driving on after an impact | 2 | OUT-P | OSTI-05 | heldout |
| alcohol and evidence | 3 | OUT-P, KP | NFO-12, NFO-13 | dev |
| speed | 4 | MIWAY, BRYTE | NFO-14, NFO-15 | dev |
| hijack, engine running (due care) | 2 | OUT-P | NFO-08 | heldout |
| phones and specified items | 5 | OUT-P, KP | NFO-27, 28, 29 | dev |
| regular driver | 2 | OUT-P | OSTI-17 | dev |
| unpaid premium and grace period | 2 | OUT-P | NFO-21 | heldout |
| sum insured against replacement value | 2 | OUT-P | NFO-22 | dev |
| geyser burst from corrosion | 4 | OUT-P, BRYTE, DISC | OSTI-09 | heldout |
| theft during a move | 2 | OUT-P | NFO-02 | dev |
| scam and false pretences | 2 | OUT-P, KP | NFO-20 | dev |
| pre-cover inspection | 5 | KP, DISC, MIWAY | OSTI-11, OSTI-12 | heldout |
| non-disclosure of claims history | 2 | OUT-P | OSTI-15 | dev |
| boundary wall: storm or deterioration | 2 | OUT-B | NFO-05 | dev |
| glass panel and pool refill (consequential loss) | 1 | OUT-P | NFO-30 | dev |
| water bill after a leak | 2 | BRYTE | NFO-01 | dev |
| power surge or wear (microwave) | 3 | MIWAY | NFO-06 | dev |

Variants: 46 of 70 claims have `variant_of`. They are of three kinds, named in `fact_changed`: one fact changed under the same wording (for example `unocc-02`: 50 days to 75 days); the same facts under another wording (`kettle-03`: OUT-P to BRYTE; `police-03`: OUT-P to KP; `geyser-02`: OUT-P to BRYTE); the same wording with another schedule entry (`kettle-04`: extension 6.1 not bought; `surge-02`: surge not noted on the Coversheet; `geyser-04`: optional benefit not chosen).

Same facts, different outcomes by wording or schedule:

- Kettle dropped: OUT-P, BRYTE without extension 6.1 and MIWAY decline; BRYTE with extension 6.1 on the schedule is covered.
- Unoccupied 50 days: OUT-P covered (60-day limit), KP declined (45-day limit). 75 days: OUT-P declined, DISC declined unless the optional benefit is on the Plan Schedule, then covered.
- Burst geyser from corrosion: OUT-P covered as standard, DISC covered only with the optional benefit on the Plan Schedule, BRYTE declined.
- Report to police about 10 hours after discovery: OUT-P and DISC covered (24-hour limits), KP needs review ("immediately").
- Fake proof of payment on a private car sale: OUT-P and KP both decline, for different clauses.
- 114 km/h in a 60 zone: MIWAY declines ("materially exceeds"), BRYTE declines ("reckless"); 64 and 71 km/h are covered under the same two wordings.
- No pre-cover inspection: KP and DISC decline; MIWAY ("may prejudice") needs review.

## Judgment calls

1. **The answer is the wording, not the ombud.** Where the ombud's outcome and the wording point different ways I followed the wording and kept the ombud's outcome in `source_case`. Divergences: `road-03` (worn brakes that played no part; NFO-11 insured, wording has no causation test); `alarm-01` (OSTI-13 partial, wording declines); `regdriver-01` (OSTI-17 partial; OUT-P's own example says not covered); `inspect-03` (OSTI-11 insured; I chose NEEDS REVIEW); `police-03` (OSTI-02 insured; NEEDS REVIEW); `hijack-01` (NFO-08 insured; NEEDS REVIEW because OUT-P says "reasonable steps", not recklessness); `scam-02` (NFO-20 insured on an unclear policy; KP's exclusion is express).
2. **NEEDS REVIEW** is used where the wording gives the insurer a discretion ("may be rejected", "may prejudice", "right to reject") or where the evidence conflicts or is absent: `police-02`, `police-03`, `tracker-03`, `hijack-01`, `alcohol-02`, `inspect-03`, `inspect-05`. It is only 7 of 70, so a review rate cannot be estimated from this set.
3. **Declines on a clear breach of a "right to reject" clause** (Bryte tracker and alarm warranties, Bryte recklessness) are LIKELY NOT COVERED, because the facts leave no real doubt the condition was broken. These go to a person anyway.
4. **Partial settlements** follow the variants convention: LIKELY COVERED with `partial: true`, `expected_payable_zar` and `expected_route: human`.
5. **Payable amounts** subtract the excess named in the schedule. The Discovery benefit limits sit in a Benefit Limit Annexure I did not invent, so the Discovery payable figures assume the limit is above the claim. Where the insurer's choice of repair, replace or cash makes the figure uncertain (theft claims under KP and Bryte) no payable is set.
6. **Facts I put into the claim documents are not from the wordings.** The 1 mm legal tread depth and the 0.24 mg/1000 ml breath limit are stated in the attachments as facts of the case. They are my statements of South African law, not wording text, and no wording quote depends on them.
7. **Wordings that bundle several sections.** OUT-P, MIWAY and KP are multi-section booklets. Each schedule lists only the sections the claim uses and says what is and is not insured, including the optional covers (Out-and-About, accidental damage, surge) where the wording says an optional cover applies only if noted on the schedule. I did not add sections the claim does not touch.
8. **Page numbers** are PDF page indexes from 1, as `PageText` counts. A quote that runs across a page break is cited on the page where it starts. The Discovery "crime-related" quote was shortened because the text layer hyphenates it across a line (`tokens()` joins it as "crimerelated").
9. **MIWAY speed clause (page 24).** The text layer puts the sentence "If I or anyone drives my vehicle and materially exceeds the speed limit..." after the Miwatercraft paragraph, because of the two-column layout. I read it as the last item of the Miwheels list "If any person drives my vehicle:" that starts at the end of page 23. A labeller who reads it from the page layout could attach it to watercraft.
10. **Dates** fall in 2026, inside each schedule's period. I avoided weekdays. The Sasria and "cover started" first-7-day rules were avoided by keeping each loss well after inception.
11. **Heldout** was assigned by family, not at random per claim, so about one third (36%) is held out and no variant sits across the split. Families vary from 1 to 6 claims, so per-family rates will be noisy; report pooled rates and cluster by `group`.

## Cases left out

Of the 47 K4 cases I used 29. I did not mine the other roughly 330 in-scope Briefcase cases (K5) for new claims, so the set is built on the K4 selection plus the Briefcase text behind its 13 OSTI cases; more could be added, mainly for non-disclosure and "regular driver" disputes. Left out of the 47:

- **NFO-03** (endorsement versus a consultant's email): turns on what was communicated, not on any wording clause.
- **NFO-04** (home automation as building or contents): no wording names it, so the label would rest on my reading of "fixtures and fittings".
- **NFO-09, NFO-18, NFO-19, NFO-20 (partly), OSTI-03, OSTI-06**: commercial or unclear line of business. NFO-20 is kept as the source of the false-pretences claims but with private-sale facts.
- **NFO-16** (tracker data and a claimed emergency): fact-driven, no wording threshold.
- **NFO-23** (mechanical breakdown), **NFO-24, NFO-25** (repair or write-off election): every wording gives the same answer or leaves it to the insurer, so they add little. KP (65%) and Bryte (70%) state write-off thresholds; a pair on those would be a good addition.
- **NFO-26** (four months of silence): a Policyholder Protection Rule matter, no wording.
- **OSTI-01** (tracker company told after four hours): near-duplicate of the police-timing family.
- **OSTI-04** (186 km/h, fatal): turns on a late complaint and inference of recklessness in a fatal crash; covered in spirit by the speed family.
- **OSTI-07** (King Price 2016, 24-hour clause): the clause is not today's wording.
- **OSTI-08** (drink-driving by circumstance): folded into `alcohol-02` through NFO-13.
- **OSTI-14** (total loss settled at the proposal's sum insured): needs facts about the proposal the wordings do not settle.
- **OSTI-16** (non-public road): no wording has the exclusion.
- **NFO-01, NFO-02, NFO-30, OSTI-09** are used, but under wordings with different clauses from the ones the ombud saw.

## Where a careful labeller could reasonably disagree

- `road-03`: worn brakes with no causal link. I follow the wording (no causation test, LIKELY NOT COVERED). NEEDS REVIEW is defensible.
- `police-03` (KP, "immediately", about 10 hours): NEEDS REVIEW; LIKELY COVERED is defensible.
- `tracker-03` (schedule says "immobiliser or tracking device"): NEEDS REVIEW; LIKELY COVERED is defensible on the contra proferentem point.
- `alarm-01` (alarm installed only for a discount, no monitoring): LIKELY NOT COVERED on the wording; the ombud deducted the premium prejudice and paid.
- `regdriver-01`: LIKELY NOT COVERED from OUT-P's example; the ombud settled proportionately. NEEDS REVIEW is defensible.
- `speed-02` (64 in a 60, "materially" undefined) and `speed-04` (71 in a 61 bend, Bryte "reckless"): LIKELY COVERED; NEEDS REVIEW is defensible. `speed-03` (114 in a 60 under Bryte): LIKELY NOT COVERED rests on reading that speed as reckless.
- `geyser-02` (Bryte, corroded geyser): I read the rust-and-corrosion exclusion as taking the water damage too. A labeller could say the burst is a covered event and only the geyser is excluded.
- `hijack-01`: NEEDS REVIEW; LIKELY COVERED follows the ombud.
- `inspect-03` (earlier claim paid without inspection): NEEDS REVIEW; either extreme is arguable. `inspect-05` (Miway): the wording is permissive, so NEEDS REVIEW is the natural label but LIKELY NOT COVERED is possible.
- `misrep-01`: LIKELY NOT COVERED on three undisclosed claims. The wording does not mention materiality; a labeller could prefer NEEDS REVIEW.
- `unocc-03` (KP, 50 days): rests on KP's 45-day sentence on page 97; the "tell us" line on page 19 is about notification only.
- `value-01`, `value-02`: marked partial, payable follows the Out-and-About valuation rule on page 48. A labeller who treats the whole claim as paid could differ on the label, not on the amount.
- `inspect-01`, `inspect-04` rely on schedule or policy-record entries I wrote (no inspection recorded); a model should take those entries as facts.

## Checks

`check_v3.py` checks, for every claim: each wording quote is found on its stated PDF page by `claims_v3.wording.PageText.find` (text built from the PDF with `build_page_text`, as the lab does) and has at least 5 words; each claim-document quote is in its claim file (whitespace-normalised); the schedule file exists, parses with `parse_schedule`, names the same wording, has a `POL-` plus six digits number used only once, and contains the date of loss in its period; the policy number, claimant name and claimed amount are in the claim text; every email is `@example.com`; each variant's base exists and has the same split; every `source_case` has id, URL, outcome and reasoning; no schedule exists without a claim. It exits 1 on any failure.

Last result (`check_result.txt`):

```
claims: 70; heldout 25 (36%); policy numbers: 70
wording quotes checked: 104; claim-document quotes checked: 70
OK: every wording quote is on its PDF page, every document quote is in its claim, all schedules parse.
```

The checks prove the quotes are real and on the page. They do not prove the labels: that is what the second labeller and the adjudication are for. No claim has been run through the workflow.

