# Insurance claims processing on Amazon Bedrock

A proof-of-concept that reads insurance claim documents from Amazon S3, extracts structured
fields, checks them against the policy, retrieves the relevant policy clauses (RAG), writes a
handler briefing with a coverage verdict, and masks PII with Amazon Bedrock Guardrails.

Built as the bonus assignment for **AWS Certified Generative AI Developer - Professional
(AIP-C01), Task 1.1: Analyze requirements and design GenAI solutions**.

**Headline result (v1.1):** on eight South African motor and household claims written to need
judgment, no configuration was reliable. The best score on the hard claims was 4 of 7, and the
model behind it answered NEEDS REVIEW to 10 of the 11 claims. The cascade (small model, escalating
to Claude Haiku 4.5) still cut cost by 82% against Haiku alone, and the citation check lifted
verified citations from 55% to 91%. But on the speed-exclusion claim, the cascade approved a claim
the policy excludes. The v1.0 result ("matched the larger model at 84% lower cost") held only
because v1.0 had no hard claims. See [Results (v1.1)](#results-v11).

## Architecture (Skill 1.1.1)

```mermaid
flowchart LR
    U[Claims team] -->|upload| S3[(Amazon S3<br/>claims/ + policies/)]
    S3 --> P[Claim processor<br/>Python + boto3]
    P -->|1. Converse + forced tool use| X[Extraction model<br/>Nova Micro]
    X --> V{2. Rule checks<br/>schema + policy rules}
    S3 -.policies.-> R[3. Policy retriever<br/>Titan Text Embeddings V2]
    V --> R
    R --> D{Issues flagged?}
    D -->|no| SM[4. Briefing<br/>Nova Micro]
    SM --> CC{4b. Citation check<br/>section real, retrieved,<br/>quote verbatim}
    CC -->|fails: escalate| SH
    D -->|yes: escalate| SH[4. Briefing<br/>Claude Haiku 4.5]
    CC -->|passes| G[5. ApplyGuardrail<br/>PII masking]
    SH --> G
    G --> C[6. Summary checks] --> O[Handler briefing<br/>+ structured record]
```

In v1.1 the briefing comes back through a forced `record_briefing` tool, with each cited policy
section carrying a verbatim quote. Code checks every citation (no judge model). A failed check on
the small model escalates the claim, and a LIKELY NOT COVERED verdict without a verified quote is
downgraded to NEEDS REVIEW.

| Stage | Model or service | Why |
|---|---|---|
| Document storage | Amazon S3 (SSE-S3, public access blocked, TLS-only, 7-day lifecycle) | Durable, event-capable store; the lifecycle rule is a cleanup safety net |
| Document understanding and extraction | Amazon Nova Micro, Converse API with a forced tool call | Extraction is a narrow, schema-bound task. Forcing the tool makes every model return arguments that match the JSON schema, so the small model scored 100% |
| Policy retrieval | Amazon Titan Text Embeddings V2 (512-dim, normalised) | Low cost; 512 dimensions are plenty for short policy clauses |
| Summary and coverage reasoning | Nova Micro by default, **Claude Haiku 4.5 when rules flag the claim or a citation fails** | Reasoning over conflicting evidence is where the small models failed (see Results) |
| Response safety | Amazon Bedrock Guardrails (ApplyGuardrail, sensitive-information filters) | Masks SSNs, card and bank numbers, emails, phones and addresses before a summary is shared |

### Key design decisions

- **Converse API, not InvokeModel.** The course sample uses `InvokeModel` with the legacy Claude
  v2 text-completion body, so every provider needs its own request and parsing code. Converse
  has one schema for every model, returns token usage and latency, and standardises tool use.
  That is what turns the model comparison into a one-line change.
- **Inference profiles.** Current models are called through cross-Region inference profile IDs
  (`us.anthropic...`, `us.amazon.nova...`) for higher throughput.
- **Structured output through tool use.** The extraction step forces a `record_claim` tool whose
  input schema is the claim schema, instead of asking for "JSON format" in the prompt.
- **Validate, then generate.** Deterministic checks (ISO dates, positive amount, policy exists,
  incident inside the coverage period, amount within the limit, claim type matches the policy)
  run before the summary. Their results are passed to the model as grounding and used to route it.
- **Prompt-injection boundary.** Claim text is wrapped in `<document>` tags, and the system
  prompt says it is data, not instructions.
- **ApplyGuardrail as a separate step.** Extraction needs the raw values, so the guardrail is
  applied only to the summary that is shared more widely. ApplyGuardrail is model-independent
  and works on text from any source.
- **Infrastructure as code.** One CloudFormation stack, created with `scripts/deploy.sh` and fully
  removed with `scripts/teardown.sh`. Nothing in the stack costs money while idle.

## Reusable components (Skill 1.1.3)

| Component | File | What it does |
|---|---|---|
| Prompt template manager | [`claims_poc/prompts.py`](claims_poc/prompts.py) | Named, versioned templates; strict missing/extra variable checks; `$var` syntax so braces in documents are safe. Mirrors Bedrock Prompt Management concepts |
| Model invoker | [`claims_poc/invoker.py`](claims_poc/invoker.py) | One Converse wrapper for all models: bounded `maxTokens`, adaptive retries, forced tool use, token/latency/cost metrics |
| Content validator | [`claims_poc/validator.py`](claims_poc/validator.py) | Schema and business-rule checks on extracted fields; summary checks (verdict present, word budget, leftover PII, verdict consistent with rule flags) |
| Policy retriever | [`claims_poc/rag.py`](claims_poc/rag.py) | Heading-based chunking, Titan V2 embeddings, policy-number metadata filter, multi-query retrieval |
| Evaluator | [`claims_poc/evaluate.py`](claims_poc/evaluate.py) | Scores runs against hand-labelled ground truth and writes the comparison report |

## Results (v1.1)

Eleven synthetic claims: the three v1.0 claims, plus eight South African claims with their own
policy wordings in rand (motor: hail, speed exclusion, hijacking, tyres; household: geyser, theft,
power surge, burglary). Seven are **hard**: they pass every rule check, so the rules give the
cascade no reason to escalate, but the right verdict still needs judgment (an unclear cause,
conflicting clauses, a decisive fact buried in an attachment, a partial payout). SA ID numbers
were removed from the documents.

| Configuration | Field accuracy | Verdict agreement | Hard-claim verdicts | Flags exact | Citations valid | Escalated | Mean latency | Cost / 10k claims |
|---|---|---|---|---|---|---|---|---|
| Claude Haiku 4.5 | 100% | 55% | 2 of 7 | 100% | 91% | n/a | 3,594 ms | $61.68 |
| Nova Lite | 100% | 45% | 4 of 7 | 100% | 55% | n/a | 2,239 ms | $1.98 |
| Nova Micro | 98% | 45% | 3 of 7 | 91% | 91% | n/a | 1,541 ms | $1.15 |
| **Nova Micro, escalate to Haiku 4.5** | 98% | 45% | 2 of 7 | 91% | 91% | 27% | **2,053 ms** | **$11.15** |
| Nova Lite, escalate to Haiku 4.5 | 100% | 45% | 3 of 7 | 100% | 91% | 27% | 2,749 ms | $12.17 |
| Nova Micro, every claim to Haiku 4.5 | 98% | 36% | 0 of 7 | 91% | 91% | 100% | 2,927 ms | $36.09 |
| Nova Lite, every claim to Haiku 4.5 | 100% | 55% | 2 of 7 | 100% | 82% | 100% | 3,148 ms | $36.96 |

Full per-claim output, every briefing and the cost range from 0% to 100% escalation:
[`results/v1.1/comparison.md`](results/v1.1/comparison.md). One run per configuration at
temperature 0.2; model spend for the whole run was $0.18. The first v1.1 run is kept in
[`results/v1.1-run1-checker-bug/`](results/v1.1-run1-checker-bug/) for the record, but its
citation figures are invalid (see its note).

### Findings (v1.1)

1. **Hard claims break every configuration.** The best hard-claim score, Nova Lite's 4 of 7,
   comes from answering NEEDS REVIEW to 10 of the 11 claims, which a claims team would not call
   help. Haiku 4.5 alone scored 2 of 7. It sent decisive claims to review (the hijacking and power
   surge claims should be covered, and the burglary with a disarmed alarm should not), and it
   approved the tyre claim, where the roadworthiness exclusion needed review.
2. **The cascade repairs reasoning, not extraction, and this run shows the cost of that.** On the
   speed claim (S3), the claimant's narrative never states the speed; the tracker extract shows
   118 km/h. No extraction kept that figure, so no configuration declined the claim. Where Nova
   Micro extracted and Haiku wrote the briefing, the verdict was **LIKELY COVERED**: paying an
   excluded claim, the failure the scenario was written to catch. Escalation made this claim
   worse: Nova Micro alone said NEEDS REVIEW, its citation then failed the check, and the claim
   went up to Haiku, which approved it.
3. **The citation check works as a routing signal.** Nova Lite on its own produced verified
   citations for 55% of claims. With failed citations escalating to Haiku, the cascades reached
   91%. Half the cascade escalations came from the citation check rather than a rule flag:
   1 of 3 for Nova Micro and 2 of 3 for Nova Lite.
4. **Cost holds up; accuracy does not come with it for free.** The Nova Micro cascade cost $11.15
   per 10,000 claims against $61.68 for Haiku alone (82% lower) and was 43% faster. But it matched
   Haiku on hard claims only because both scored 2 of 7, and it trailed Haiku overall (45% against
   55%).
5. **One extraction error becomes a false rule flag.** Nova Micro labelled the power surge claim
   with the wrong claim type, so the rule check flagged a type mismatch. That single miss explains
   its 98% field accuracy and its 50% flag precision.
6. **Single runs are noisy.** The same model on the same claim gave different verdicts in
   different configurations (Haiku on the geyser claim: NEEDS REVIEW alone, LIKELY COVERED after
   Nova Micro extraction). Treat the table as patterns, not rates.

**What this means for a design:** claims that pass every rule check but carry a real judgment
call should go to a person, and the extractor needs slots for decisive facts (speed, alarm
status, the date damage was first noticed) or the briefing model needs the source document.

## Results (v1.0)

Three synthetic claims ([`data/claims`](data/claims)) designed to get harder:
a clean auto claim form; a free-text home claim email with a lower-case policy number, the date
in words, a distractor amount and PII in the signature; and a messy travel claim with a DD/MM
date, two incidents, a total above the policy limit, and an SSN and a card number in the body.

| Model | Field accuracy | Verdict agreement | Rule flags caught | Mean latency | Cost / claim | Cost / 10k claims |
|---|---|---|---|---|---|---|
| **Nova Micro, escalate to Haiku 4.5** | 100% | **100%** | 100% | **1,732 ms** | **$0.00060** | **$6.03** |
| Nova Lite, escalate to Haiku 4.5 | 100% | 100% | 100% | 2,370 ms | $0.00071 | $7.08 |
| Claude Haiku 4.5 | 100% | 100% | 100% | 2,820 ms | $0.00382 | $38.20 |
| Nova Micro | 100% | 67% | 100% | 1,391 ms | $0.00008 | $0.78 |
| Nova Lite | 100% | 67% | 100% | 1,819 ms | $0.00013 | $1.31 |

Full per-claim output, including every generated summary: [`results/comparison.md`](results/comparison.md).
Latency is the sum of the extraction and summary model calls reported by Converse. Cost uses
on-demand us-east-1 list prices and leaves out the few cents of embedding and guardrail charges.

### Findings

1. **Extraction is solved by schema, not model size.** With forced tool use, all three models
   extracted every field correctly, including "pol-200871", "Saturday 3 October 2026" and
   "22/07/2026", and ignored the distractor amount.
2. **Reasoning is where small models fail.** On the over-limit travel claim, Nova Lite returned
   LIKELY COVERED while noting that the amount exceeded the limit. Nova Micro returned LIKELY NOT
   COVERED and invented a medical exclusion. Haiku 4.5 correctly returned NEEDS REVIEW.
3. **Cascading gets the best of both.** The rule checks are deterministic and run before the
   summary, so they are a free routing signal. Escalating only the flagged claims kept Haiku's
   accuracy at about one sixth of its cost.
4. **One query can miss parts of a multi-incident claim.** A single embedding of "suitcase stolen
   and a fall needing hospital treatment" retrieved Baggage, Exclusions and Trip Cancellation,
   but not **Emergency Medical**, and the summary then wrongly said medical costs were not
   covered. Splitting the description into sentences and merging the per-query results
   (multi-query retrieval) fixed it.
5. **Guardrails trade recall for precision.** The `ADDRESS` filter correctly masked the street
   address, but it also masked the city name "Lisbon". For a claims team that may be acceptable.
   For other audiences, a custom regex filter or a narrower entity list would be better.

**Review of v1.0.** Julie Elkins reviewed the code and found five problems. The biggest: the only
hard claim in the set was also the only one a rule flagged, so routing on rule flags could not
fail. The test confounded the flag with the difficulty. Her other points were the cost, which was
quoted at one escalation rate; a scoring bug (`flags_ok` used a subset check, so extra flags
passed); no statement of what the design does not cover; and no check that the clauses a model
cites were retrieved. Nova Micro's invented medical exclusion is the example. v1.1 below
addresses all five.

**Caveat:** three documents are enough to show the patterns, not to prove them. A production
evaluation would use hundreds of labelled claims, LLM-as-a-judge scoring of summary quality
(for example Amazon Bedrock Evaluations), and confidence intervals.

## v1.1 changes

| Review point | Change | Where |
|---|---|---|
| Flag scoring bug | Exact matching per claim, with flag precision and recall micro-averaged and reported separately. The rules are deterministic, so these numbers mostly measure extraction. | `evaluate.py` `score_result`, `summarise` |
| Cost at one rate | Cost is reported as a range from 0% to 100% escalation. Both ends are measured on every claim: the small model alone, and the cascade with every claim forced up (`--escalate-all`). | `evaluate.py` `cost_band`, `compare --escalate-all` |
| Citations not checked | The briefing comes back through a forced `record_briefing` tool, and each citation carries a verbatim quote. Code checks that the section exists in the policy, was retrieved, and contains the quote. A failed check on the small model escalates the claim. A LIKELY NOT COVERED verdict with no verified quote is downgraded to NEEDS REVIEW. No judge model is involved. | `citations.py`, `processor.py`, prompt `brief_claim` v1.3 |
| Hard claims missing | Claims that pass every rule check but still need judgment, scored as their own stratum ("hard-claim verdicts"). | `data/`, `ground_truth.json` (`hard: true`) |
| Scope not stated | The section below. | README |

The policy schedule (number, type, period, limit and excess) is always given to the briefing
model as its own citable section, so an over-limit statement can be verified too. Policies may be
written in rand, and SA wordings label the deductible "Excess"; the parser accepts both. Results
go to `results/v1.1/`, and the v1.0 results stay in `results/` for comparison.

## What this design doesn't cover

- **Text documents only.** The processor decodes the S3 object as UTF-8 text. Scanned PDFs,
  photos of damage, handwritten forms, tables and attached invoices are not read. Production would
  put a document front end first (Amazon Bedrock Data Automation or Amazon Textract), and Nova
  Micro, which is text-only, could not take images directly.
- **The cascade repairs reasoning, not extraction.** Escalation hands the briefing to the larger
  model, but that model sees the extracted fields and retrieved clauses, not the claim document.
  If extraction drops a decisive fact, escalation cannot recover it. The v1.0 results show this:
  the extracted description for the home claim lost "no sign of an earlier leak", and the
  escalated briefing for the auto claim said no police report number was given when the document
  had one.
- **No schema slots for many decisive facts.** Police case numbers, who instructed the claimant,
  when damage was first noticed and line items are not extracted, so they cannot be checked.
- **One claim per document, in English.** Several claims in one document and non-English claims
  are not handled.
- **Prompt injection through extracted text.** Claim text is fenced as data, but text the model
  writes into the description is passed on to the briefing prompt. A planted instruction could
  ride through that path.
- **Citations are checked; reasoning is not.** The check proves a quoted clause is real and was
  retrieved. It cannot prove that the clause supports the verdict. That needs a human or a judge
  model, and the claims that most need judgment should go to a human.
- **Small evaluation.** A handful of synthetic claims, one run each at temperature 0.2. The
  numbers show patterns, not rates. A real evaluation needs hundreds of labelled claims, repeated
  runs and confidence intervals.
- **Not a claims system.** There is no workflow, audit trail, assessor hand-off, PPR complaint
  timeline or POPIA records handling. It is the decision-support step only.

## Run it

Prerequisites: Python 3.10+, the AWS CLI, an AWS account with Bedrock model access in us-east-1,
and credentials in your environment (`AWS_PROFILE`, `AWS_REGION`).

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -t .      # offline unit tests

./scripts/deploy.sh                            # S3 bucket + guardrail stack, uploads sample data
python -m claims_poc process claims/claim-003-travel.txt --model nova-micro --escalate-to haiku-4.5
python -m claims_poc compare --escalate-all --max-usd 0.50   # all models, cascades, cost range -> results/v1.1/

./scripts/teardown.sh                          # empties the bucket and deletes the stack
```

A full v1.1 comparison run (7 configurations, 11 claims, 77 pipeline runs) cost $0.18 in model
spend.

## Next steps

- Replace the in-memory retriever with **Amazon Bedrock Knowledge Bases** on S3 Vectors, with
  `policy_number` metadata filtering
- Trigger processing from **S3 event notifications to AWS Lambda**, and run the multi-step flow on
  **AWS Step Functions** with a human-review state for NEEDS REVIEW claims
- Support PDFs and scanned forms with **Amazon Bedrock Data Automation** or Amazon Textract
- Add a feedback endpoint for handler corrections, and grow them into an evaluation dataset

## Disclaimer

Educational project. All people, policies and claims are fictitious. Running it creates AWS
resources that may incur charges; run the teardown script when you are finished.
