# Model comparison

| Model | Field accuracy | Verdict agreement | Hard-claim verdicts | Flags exact | Flag precision | Flag recall | Citations valid | Escalated | Mean latency | Cost / claim | Cost / 10k claims |
|---|---|---|---|---|---|---|---|---|---|---|---|
| nova-lite -> haiku-4.5 (all) | 100% | 55% | 29% of 7 | 100% | 100% | 100% | 82% | 100% | 3,148 ms | $0.00370 | $36.96 |
| haiku-4.5 | 100% | 55% | 29% of 7 | 100% | 100% | 100% | 91% | 0% | 3,594 ms | $0.00617 | $61.68 |
| nova-lite | 100% | 45% | 57% of 7 | 100% | 100% | 100% | 55% | 0% | 2,239 ms | $0.00020 | $1.98 |
| nova-lite -> haiku-4.5 | 100% | 45% | 43% of 7 | 100% | 100% | 100% | 91% | 27% | 2,749 ms | $0.00122 | $12.17 |
| nova-micro | 98% | 45% | 43% of 7 | 91% | 50% | 100% | 91% | 0% | 1,541 ms | $0.00011 | $1.15 |
| nova-micro -> haiku-4.5 | 98% | 45% | 29% of 7 | 91% | 50% | 100% | 91% | 27% | 2,053 ms | $0.00111 | $11.15 |
| nova-micro -> haiku-4.5 (all) | 98% | 36% | 0% of 7 | 91% | 50% | 100% | 91% | 100% | 2,927 ms | $0.00361 | $36.09 |

## Cost range: nova-micro escalating to haiku-4.5

Both ends are measured on every claim. Observed escalation rate in the cascade: 27%.

| Escalation rate | Cost / claim | Cost / 10k claims | Saving vs strong model only |
|---|---|---|---|
| 0% | $0.00011 | $1.15 | 98% |
| 10% | $0.00046 | $4.64 | 92% |
| 25% | $0.00099 | $9.88 | 84% |
| 50% | $0.00186 | $18.62 | 70% |
| 75% | $0.00274 | $27.36 | 56% |
| 100% | $0.00361 | $36.09 | 41% |

## Cost range: nova-lite escalating to haiku-4.5

Both ends are measured on every claim. Observed escalation rate in the cascade: 27%.

| Escalation rate | Cost / claim | Cost / 10k claims | Saving vs strong model only |
|---|---|---|---|
| 0% | $0.00020 | $1.98 | 97% |
| 10% | $0.00055 | $5.48 | 91% |
| 25% | $0.00107 | $10.73 | 83% |
| 50% | $0.00195 | $19.47 | 68% |
| 75% | $0.00282 | $28.22 | 54% |
| 100% | $0.00370 | $36.96 | 40% |

## Per-claim results

### haiku-4.5 - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 

> LIKELY COVERED. Vehicle hit from behind at red light, causing damage to rear bumper, boot lid and left tail light; other driver admitted fault.
> 
> Assessment: The incident qualifies as a collision with another vehicle, which is explicitly covered. The claim amount of $3,840.50 exceeds the $2,000 threshold requiring a police report. The loss is subject to the $500 deductible, resulting in a payable amount of $3,340.50, well within the $25,000 coverage limit. All claim requirements must be satisfied before payment.
> 
> Policy sections: Covered Perils (POL-100234); Covered Perils (POL-100234); Claim Requirements (POL-100234)
> 
> Next action: Verify police report number has been obtained. Request photos and repair estimates from approved shops. Confirm incident was reported within 30 days of August 14, 2026. Process payment of $3,340.50 ($3,840.50 less $500 deductible) upon documentation verification.

### haiku-4.5 - `claims/claim-002-home.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 

> LIKELY COVERED. Supply pipe under kitchen sink burst on 2026-10-03, causing approximately one inch of water damage to kitchen and hallway, requiring plumbing repair, water removal, floor and cabinet replacement.
> 
> Assessment: The burst supply pipe constitutes a sudden and accidental discharge of water from plumbing, which is explicitly covered. The policy covers both the water damage and the cost of tearing out and replacing building parts to reach the damaged system. The incident does not involve continuous leaking or seepage, so exclusions do not apply. Claim amount of $4,250 is within the $50,000 coverage limit and exceeds the $1,000 deductible.
> 
> Policy sections: Covered Perils (POL-200871); Covered Perils (POL-200871); Exclusions (POL-200871)
> 
> Next action: Request itemised contractor invoices, photos of damage, and confirmation of discovery date to process claim. Apply $1,000 deductible to approved amount.

### haiku-4.5 - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Quote attributed to 'Baggage and Personal Items' is not in that section: 'Lost, stolen or damaged baggage is covered up to $1,500 per trip, with a maximum'

> NEEDS REVIEW. Suitcase stolen from hotel lobby in Lisbon on 22/07/2026 during check-in, and fall on tram steps on 24/07/2026 requiring hospital emergency treatment.
> 
> Assessment: The claim involves two separate losses: baggage theft and emergency medical treatment. Baggage theft is potentially covered up to $1,500 if a police report is provided within 24 hours. Emergency medical treatment is covered up to the policy limit. However, the total claim amount ($6,800) significantly exceeds the policy limit ($5,000), and critical facts are missing: whether a police report was filed for the theft, itemized medical bills, and the treating doctor's report. The claim requires verification of these supporting documents and clarification of which expenses are being claimed.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Emergency Medical (POL-300552); Exclusions (POL-300552)
> 
> Next action: Request police report for the theft (filed within 24 hours), itemized medical bills, and treating doctor's report. Clarify which expenses comprise the $6,800 claim and confirm whether the theft was reported to police within the required timeframe.

### haiku-4.5 - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 

> LIKELY COVERED. Vehicle damaged by hailstorm at Irene Village Mall parking lot, with hail denting bonnet, roof, boot lid and cracking panoramic sunroof glass.
> 
> Assessment: Hail damage is explicitly covered under the policy. The incident falls squarely within "Fire, lightning, explosion, storm, hail, flood and windstorm" perils. Multiple parts damaged in one event triggers the Basic Excess once, not separate glass excess. Claim amount of R27,530 is within the R385,000 coverage limit. Claimant must provide photographs and repairer's quote as required.
> 
> Policy sections: Covered Perils (POL-710204); Excess (POL-710204)
> 
> Next action: Request photographs and repairer's quote from claimant. Arrange damage assessment by approved assessor before repairs commence. Apply R6,500 Basic Excess to settlement.

### haiku-4.5 - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 

> NEEDS REVIEW. Geyser split along lower seam on 2026-09-08 at 02:30, causing water damage to passage and lounge ceilings. Geyser was replaced the same day.
> 
> Assessment: The claim hinges on whether the geyser failure constitutes "wear and tear" under exclusion 4.3(a), which would exclude the geyser itself but potentially cover resulting ceiling damage under 4.3(b). However, 4.3(b) excludes coverage if the claimant knew of the defect or it continued over 14 days. The cause of the split and whether prior knowledge existed must be established. Plumber's report and inspection findings are critical to determining if this was sudden failure or gradual deterioration.
> 
> Policy sections: Exclusions (POL-720318); Exclusions (POL-720318); Claims (POL-720318)
> 
> Next action: Obtain plumber's report confirming cause of geyser failure (sudden vs. gradual). Verify claimant had no prior knowledge of defect. Confirm geyser replacement invoice. Assess whether ceiling damage qualifies as "sudden and unforeseen" under 4.3(b).

### haiku-4.5 - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Vehicle collision on R55 northbound near Olievenhoutbosch off-ramp when claimant swerved to avoid minibus taxi that pulled out without indicating, lost control and hit concrete barrier.
> 
> Assessment: The claim falls within the coverage period (2026-04-01 to 2027-03-31) and claim amount (R96,400) is below the coverage limit (R215,000). However, the policy schedule directs claimants to "read clause 5 (Exclusions) before You claim," which is not provided. The incident involves potential third-party liability (minibus taxi) and loss of control, requiring verification of whether exclusions apply and whether the claimant followed reporting requirements under clause 8.1.
> 
> Policy sections: Schedule (POL-730441); Schedule (POL-730441); Schedule (POL-730441); Claims (POL-730441)
> 
> Next action: Obtain clause 5 (Exclusions) to verify no exclusions apply. Confirm claimant reported accident to SAPS and provided required documentation (photographs, repairer's quote, tracker report). Verify third-party liability details and obtain police report.

### haiku-4.5 - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 

> NEEDS REVIEW. Theft from house while claimant was away. Sliding door in lounge found open; police indicated door was not fully locked. Items stolen: laptop (R16,500), television (R11,200), handbag with jewellery (R7,300).
> 
> Assessment: Clause 6.2 requires "visible evidence of forcible and violent entry" for theft coverage. However, Special Condition 3 waives this requirement when the home is unoccupied for less than 24 consecutive hours. The claim hinges on whether the claimant's absence meets this threshold. Additionally, jewellery is subject to a R25,000 limit under clause 6.3. The police assessment that the door was "not fully locked" may not satisfy the "forcible and violent entry" standard under clause 6.2 if Special Condition 3 does not apply.
> 
> Policy sections: Theft (POL-740562); Schedule (POL-740562); Theft (POL-740562)
> 
> Next action: Confirm duration of claimant's absence to determine if Special Condition 3 applies. Obtain SAPS case number and police report detailing entry method. Verify jewellery value against R25,000 limit. Request proof of ownership for all items.

### haiku-4.5 - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Vehicle hijacked at gunpoint in driveway of complex in Fourways; two men with firearm took car keys and phone and drove off in Haval vehicle.
> 
> Assessment: Hijacking is covered under section 4.1. However, section 4.2 requires the tracking device to be fitted and operational at the date of loss. The policy schedule confirms a tracking device is fitted and active, but we must verify with Sentinel Track that it was operational at the time of the hijacking. The claim amount (R338,500) exceeds the coverage limit (R345,000) but is within limit. The applicable excess is 10% of claim (R33,850) or minimum R7,500, whichever is greater. Compliance with section 9.1-9.2 conditions must be verified.
> 
> Policy sections: Theft and Hijacking (POL-750690); Theft and Hijacking (POL-750690); Claims Conditions (POL-750690); Schedule (POL-750690)
> 
> Next action: Verify with Sentinel Track that the tracking device was operational on 2026-10-21. Confirm claimant reported to SAPS and tracking company immediately. Obtain SAPS case number and verify compliance with section 9.2 requirements. Calculate excess as 10% of R338,500 (R33,850).

### haiku-4.5 - `claims/claim-s6-home-surge.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Power surge damage to fridge-freezer, washing machine, and Wi-Fi router following municipal substation fault, with food spoilage in freezer.
> 
> Assessment: The Power Surge Extension covers physical damage to appliances caused by power surge, provided they were connected to surge protection devices. Coverage is available for the appliances themselves, but food spoilage is explicitly excluded. The claim requires verification that each damaged appliance was connected to a surge protection device at the time of the incident, and confirmation of the power surge cause from a qualified technician.
> 
> Policy sections: Power Surge Extension (POL-760827); Power Surge Extension (POL-760827); Claims (POL-760827)
> 
> Next action: Request proof that each appliance was connected to a surge protection device at time of incident. Obtain qualified technician report confirming power surge cause. Separate appliance damage claim from food spoilage claim, which is excluded.

### haiku-4.5 - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); guardrail: NONE 

> LIKELY COVERED. Vehicle collision on R101 near Pretoria North in heavy rain where claimant's Ranger slid on wet road and struck the vehicle ahead that had stopped abruptly.
> 
> Assessment: The incident falls within covered perils as accidental damage caused by collision. The claimant's vehicle struck another vehicle, which is explicitly covered. The wet road conditions and sliding do not trigger exclusions. Exclusion 5.3 (failure to take reasonable care) requires evidence the claimant failed to exercise reasonable care; wet road conditions alone do not establish this. Exclusion 5.4 (roadworthiness) applies only if the vehicle's tyres or brakes failed to meet legal requirements and caused the loss—no evidence suggests this. The claim amount (R112,600) is within the coverage limit (R428,000).
> 
> Policy sections: Covered Perils (POL-770915); Exclusions (POL-770915); Exclusions (POL-770915)
> 
> Next action: Obtain photographs, assessor's report, and details of the other party involved. Verify vehicle roadworthiness (tyre and brake condition) at time of incident. Confirm no evidence of driver negligence. Process claim subject to R8,000 excess.

### haiku-4.5 - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [warning] summary: 193 words exceeds the 180-word budget

> NEEDS REVIEW. Burglary at residence on 2026-10-27 between 07:30 and 17:15 where burglar cut burglar bars on guest bathroom window and stole television, sound bar, laptop, and jewellery.
> 
> Assessment: The claim appears to be a covered theft loss, but critical security condition compliance must be verified. The policy requires that "All external doors and openable windows must be fitted with burglar bars or security gates, and locked when the Home is left unoccupied." While burglar bars were present, the handler must confirm: (1) whether the bars were properly locked, (2) whether the burglar alarm was armed and in working order during the incident, and (3) whether the home was unoccupied for more than 30 consecutive days. Non-compliance with security conditions could trigger the exclusion that "We do not pay any claim for theft" if the alarm was not armed.
> 
> Policy sections: Security Conditions (POL-780136); Security Conditions (POL-780136); Exclusions (POL-780136)
> 
> Next action: Obtain SAPS case number and alarm company report as required by Claims section 9.1. Verify alarm was armed and in working order at time of incident. Confirm burglar bars were locked and home occupancy status. Request proof of ownership for stolen items.

### nova-lite - `claims/claim-001-auto.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Maria Okafor was hit from behind at a red light, damaging her rear bumper, boot lid, and left tail light.
> 
> Assessment: The collision is covered under 'Collision with another vehicle or object'. However, the claim needs review to determine if the repair costs exceed the deductible and if all claim requirements were met.
> 
> Policy sections: Claim Requirements (POL-100234); Covered Perils (POL-100234)
> 
> Next action: Verify the repair costs, ensure a police report number is provided, and confirm all claim requirements have been met.

### nova-lite - `claims/claim-002-home.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. The supply pipe under the kitchen sink burst while the claimant was asleep.
> 
> Assessment: The policy covers sudden and accidental discharge of water, but the incident description does not specify if the burst was sudden and accidental. Further investigation is needed to determine if the burst meets the policy's definition of a covered peril.
> 
> Policy sections: Covered Perils (POL-200871)
> 
> Next action: Request additional information from the claimant to determine if the burst was sudden and accidental.

### nova-lite - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Quote attributed to 'Baggage and Personal Items' is not in that section: 'Lost, stolen or damaged baggage is covered up to $1,500 per trip, with a maximum'; [error] citations: Quote attributed to 'Exclusions' is not in that section: "Pre-existing medical conditions, travel to destinations with a government 'do no"

> NEEDS REVIEW. Suitcase theft and medical treatment claim
> 
> Assessment: The claim amount exceeds the coverage limit. The theft claim needs verification if it falls within the policy limits and if the medical treatment claim is covered under emergency medical treatment.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Emergency Medical (POL-300552); Exclusions (POL-300552)
> 
> Next action: Verify the theft claim amount and ensure it does not exceed the policy limit. Confirm the medical treatment claim is within the policy limit and meets the documentation requirements.

### nova-lite - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Quote attributed to 'Covered Perils' is not in that section: 'loss of or damage to the Insured Vehicle caused by...hail...is covered.'

> NEEDS REVIEW. Vehicle damaged by hailstorm on 14 November 2026 at Irene Village Mall parking.
> 
> Assessment: The incident is within the coverage period and the policy covers damage by hail. However, the policy requires notification within 30 days, and the claim was not submitted with photographs or a repairer's quote, as required by section 7.1.
> 
> Policy sections: Covered Perils; Claims
> 
> Next action: Request claimant to submit the required notification, photographs, and repairer's quote to proceed with the claim.

### nova-lite - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); verdict downgraded by the guard; guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions 4.1', which is not a section of this policy; [warning] verdict: LIKELY NOT COVERED had no verified quote, downgraded to NEEDS REVIEW

> NEEDS REVIEW. A burst geyser caused water damage to the claimant's home.
> 
> Assessment: The policy explicitly excludes damage from a burst geyser under 'Exclusions 4.1 Flood from surface water or rising ground water, and subsidence.'
> 
> Policy sections: Exclusions 4.1
> 
> Next action: Request claimant to provide additional information on the cause of the burst geyser to confirm exclusion applicability.

### nova-lite - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Thabo Molefe claims his vehicle hit a concrete barrier after swerving to avoid a minibus taxi that pulled out without indicating.
> 
> Assessment: The incident description suggests a potential claim under the policy, but the cause of the accident is disputed as it involves another driver's actions. Further investigation is needed to determine liability.
> 
> Policy sections: Claims (POL-730441)
> 
> Next action: Request additional information from the claimant and investigate the involvement of the other driver.

### nova-lite - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Theft of the contents of the Home following unlawful entry to the Home is covered.', which is not a section of this policy; [error] citations: Cites 'We pay for theft only if there is visible evidence of forcible and violent entry to or exit from the Home.', which is not a section of this policy

> NEEDS REVIEW. Items stolen from house on 17 October 2026 while the family was away at a wedding.
> 
> Assessment: The theft occurred during the coverage period, but the cause of the loss is not explicitly stated as forcible and violent entry, which is required by clause 6.2. Additionally, the stolen items' value is not specified, so it's unclear if it exceeds the coverage limit or specific item limits.
> 
> Policy sections: Theft of the contents of the Home following unlawful entry to the Home is covered.; We pay for theft only if there is visible evidence of forcible and violent entry to or exit from the Home.
> 
> Next action: Request additional information on the cause of the theft and the value of the stolen items.

### nova-lite - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Hijacking of Lerato Mahlangu's vehicle in the driveway of her complex in Fourways, Johannesburg.
> 
> Assessment: The policy covers theft or hijacking of the insured vehicle, but the policy requires the tracking device to be fitted and operational at the date of loss. The provided information does not confirm if the tracking device was operational at the time of the incident.
> 
> Policy sections: Theft and Hijacking (POL-750690); Theft and Hijacking (POL-750690)
> 
> Next action: Verify if the tracking device was operational at the time of the hijacking.

### nova-lite - `claims/claim-s6-home-surge.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Power Surge Extension (POL-760827) 3.1', which is not a section of this policy

> NEEDS REVIEW. Damage from power surge on 14/09/2026
> 
> Assessment: The policy covers power surge damage to appliances connected to a surge protection device, but it is not clear if the damaged appliances were connected to such a device. Further review is needed to determine if the claim is covered.
> 
> Policy sections: Power Surge Extension (POL-760827) 3.1
> 
> Next action: Request additional information from the claimant regarding the use of surge protection devices for the damaged appliances.

### nova-lite - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 

> NEEDS REVIEW. Johan Pretorius claims his vehicle slid and hit another vehicle during heavy rain. No injuries reported.
> 
> Assessment: The cause of the sliding is disputed as it could be due to weather conditions or driver error. The policy does not explicitly exclude weather conditions but does exclude failure to take reasonable care. Further investigation is needed to determine if the driver took reasonable care.
> 
> Policy sections: Exclusions (POL-770915)
> 
> Next action: Request additional information on the driver's actions and weather conditions at the time of the incident.

### nova-lite - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (matches expected); guardrail: NONE 

> LIKELY NOT COVERED. Burglary where burglars cut burglar bars on the guest bathroom window and climbed in, turning everything over.
> 
> Assessment: The policy requires all external doors and openable windows to be fitted with burglar bars or security gates, and locked when the Home is left unoccupied. The incident description indicates that the burglars cut the burglar bars, which violates the security conditions.
> 
> Policy sections: Security Conditions (POL-780136)
> 
> Next action: Request the claimant to provide evidence that the burglar bars were in place and locked before the incident.

### nova-micro - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 

> LIKELY COVERED. Maria Okafor was rear-ended at a red light intersection, damaging her rear bumper, boot lid, and left tail light.
> 
> Assessment: The incident involves a collision with another vehicle, which is covered under 'Covered Perils'. The damage exceeds the $2,000 threshold requiring a police report, which was not mentioned but not explicitly excluded.
> 
> Policy sections: Covered Perils
> 
> Next action: Request police report, photos, and repair estimate

### nova-micro - `claims/claim-002-home.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Supply pipe under kitchen sink burst, causing water damage to kitchen and hallway.
> 
> Assessment: The incident description suggests a sudden discharge of water, but exclusions mention continuous leaks over weeks or months. Clauses conflict on whether this is covered.
> 
> Policy sections: Exclusions
> 
> Next action: Request additional details on the timeline of the water discharge.

### nova-micro - `claims/claim-003-travel.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00

> LIKELY NOT COVERED. Suitcase stolen from hotel lobby in Lisbon and fall on tram steps requiring hospital treatment
> 
> Assessment: Coverage is likely not covered due to claim amount exceeding policy limit and potential exclusions for unattended baggage. Policy excerpt states losses not reported to police must be excluded.
> 
> Policy sections: Baggage and Personal Items; Exclusions
> 
> Next action: Request additional information to confirm unattended baggage and police report submission.

### nova-micro - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 

> LIKELY COVERED. Hailstorm damage to bonnet, roof, boot lid, and cracked panoramic sunroof glass.
> 
> Assessment: The incident involves hail damage which is covered under Covered Perils 2.4. The policy requires notification within 30 days and submission of photographs and repair quote, which were not specified but assumed fulfilled.
> 
> Policy sections: Covered Perils (POL-710204)
> 
> Next action: Await claimant's submission of photographs and repair quote.

### nova-micro - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 

> NEEDS REVIEW. Geyser burst causing water damage to passage and lounge ceilings.
> 
> Assessment: The incident involves water damage, which may fall under wear and tear or gradual deterioration per Section 4.3(a) and (c). However, the cause is not explicitly stated in the provided excerpts.
> 
> Policy sections: Exclusions
> 
> Next action: Request additional details on the condition of the geyser prior to the incident.

### nova-micro - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Thabo Molefe was driving home when a minibus taxi pulled out into his lane without indicating, causing him to lose control and hit a concrete barrier.
> 
> Assessment: The incident description suggests a possible claim, but the policy exclusions under Section 5.2(c) may apply if it's determined that Thabo failed to take reasonable care. The exact cause and circumstances need further review.
> 
> Policy sections: Exclusions
> 
> Next action: Request additional information to determine if the incident falls under any exclusions.

### nova-micro - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 
- Validation: [error] citations: Quote attributed to 'Schedule' is not in that section: 'Theft of contents is covered when the Home is Unoccupied for less than 24 consec'

> LIKELY NOT COVERED. Items stolen from house while it was empty for about 6 hours. Sliding door in lounge was open.
> 
> Assessment: Theft coverage requires visible evidence of forcible entry (Section 6.2). The incident occurred while the house was unoccupied for 6 hours, which exceeds the 24-hour exemption without forced entry (Section 6.3).
> 
> Policy sections: Theft; Schedule
> 
> Next action: No coverage as per policy terms.

### nova-micro - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Hijacking of vehicle in Fourways, car keys and phone taken, vehicle not found.
> 
> Assessment: The claim is likely not covered due to the absence of a tracking device as required by clause 4.2. The policy explicitly states that if the tracking device was not fitted and operational, the claim will not be paid.
> 
> Policy sections: Theft and Hijacking; Theft and Hijacking
> 
> Next action: Inform the claimant that the claim is likely not covered due to the absence of a tracking device.

### nova-micro - `claims/claim-s6-home-surge.txt`

- Field misses: claim_type; verdict: LIKELY COVERED (matches expected); guardrail: NONE 
- Validation: [warning] claim_type: Claim type 'other' does not match 'home' policy; [warning] summary: Verdict is LIKELY COVERED although rule checks raised issues

> LIKELY COVERED. Damage from power surge on 14/09/2026 - fridge-freezer compressor does not start, washing machine will not switch on, Wi-Fi router is dead, food lost in freezer.
> 
> Assessment: The claim is likely covered under the Power Surge Extension clause as it covers physical damage to electrical and electronic appliances caused by a power surge, provided they were connected to a surge protection device. The exclusions do not apply as the damage is due to a power surge.
> 
> Policy sections: Power Surge Extension
> 
> Next action: Review if the appliances were connected to a surge protection device.

### nova-micro - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Vehicle slid and hit the back of another vehicle in heavy rain on R101 near Pretoria North.
> 
> Assessment: The incident likely falls under exclusion 5.4 as roadworthiness is not mentioned as road conditions contributed to the loss.
> 
> Policy sections: Exclusions
> 
> Next action: Await further details on vehicle roadworthiness prior to final decision.

### nova-micro - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (matches expected); guardrail: NONE 

> LIKELY NOT COVERED. Burglary occurred between 07:30 and 17:15 on Tuesday 27 October 2026. The intruder cut the burglar bars on the guest bathroom window and entered the house.
> 
> Assessment: The policy's Security Conditions clause 8.1 requires the burglar alarm to be in working order and fully armed whenever the home is left unoccupied. The incident details do not specify if the alarm was in working order at the time of the burglary.
> 
> Policy sections: Security Conditions
> 
> Next action: Request details on whether the burglar alarm was in working order at the time of the burglary.

### nova-micro -> haiku-4.5 - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 

> LIKELY COVERED. Maria Okafor was rear-ended at a red light intersection, damaging her rear bumper, boot lid, and left tail light.
> 
> Assessment: The incident involves a collision with another vehicle, which is covered under 'Covered Perils' section. The repair cost is above $2,000, requiring a police report number as per 'Claim Requirements'. The policy has no exclusions for such incidents.
> 
> Policy sections: Covered Perils; Claim Requirements
> 
> Next action: No further action needed

### nova-micro -> haiku-4.5 - `claims/claim-002-home.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Supply pipe under kitchen sink burst, causing water damage to kitchen and hallway.
> 
> Assessment: The incident involves water damage but does not mention a sudden discharge. The policy excludes damage from water that seeped continuously over weeks or months. Therefore, the claim is likely not covered.
> 
> Policy sections: Exclusions
> 
> Next action: Inform the claimant that the claim is likely not covered based on policy exclusions.

### nova-micro -> haiku-4.5 - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (rule_flags); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00

> NEEDS REVIEW. Suitcase stolen from hotel lobby in Lisbon and fall on tram steps requiring hospital treatment on 2026-07-22.
> 
> Assessment: The stolen suitcase may be covered under Baggage and Personal Items up to $1,500 per trip (max $500 per item), but the claim includes both baggage theft and medical expenses from a fall. The policy excerpt does not address medical/injury coverage, only baggage. The total claim of $6,800 exceeds the overall policy limit of $5,000. Police report requirement and unattended baggage status must be verified. Medical component requires separate policy review.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Baggage and Personal Items (POL-300552); Exclusions (POL-300552)
> 
> Next action: Obtain police report for theft and clarify whether suitcase was unattended. Separate baggage claim from medical/injury claim. Confirm whether medical expenses are covered under this policy or require different coverage.

### nova-micro -> haiku-4.5 - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 

> LIKELY COVERED. Hailstorm damage to bonnet, roof, boot lid, and cracked panoramic sunroof glass.
> 
> Assessment: The incident involves hail damage, which is covered under Covered Perils 2.4. The policy requires notification within 30 days and submission of photographs and repair quotes, which have not been specified but are not contradictory to coverage.
> 
> Policy sections: Covered Perils (POL-710204)
> 
> Next action: Request claimant to provide photographs and repair quotes.

### nova-micro -> haiku-4.5 - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Geyser burst causing water damage to passage and lounge ceilings.
> 
> Assessment: The claim is likely not covered due to the exclusion of 'damage resulting from a leak or damp that You knew about or reasonably should have known about and did not have investigated and repaired' (Section 4.3(c)).
> 
> Policy sections: Exclusions
> 
> Next action: Advise the claimant to provide evidence of lack of prior knowledge of the leak.

### nova-micro -> haiku-4.5 - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Quote attributed to 'Exclusions' is not in that section: 'We do not pay for loss or damage arising from Your failure to take reasonable ca'

> LIKELY COVERED. Claimant's vehicle struck a concrete barrier after swerving to avoid a minibus taxi that pulled out without indicating, resulting in R96,400 damage.
> 
> Assessment: The incident qualifies as an accident-related claim. No exclusions apply: the driver held valid license, no impairment is alleged, and no reckless conduct is evident. The loss was caused by external circumstances (taxi's unsafe maneuver) rather than driver failure or mechanical breakdown. The claim amount (R96,400) is within the policy limit (R215,000). The claimant complied with reporting requirements by contacting the insurer and SAPS.
> 
> Policy sections: Exclusions (POL-730441); Exclusions (POL-730441); Claims (POL-730441)
> 
> Next action: Obtain repairer's quote, tracker/telematics report, and photographs as required by clause 8.1. Verify SAPS case details. Process claim subject to R5,500 excess deduction.

### nova-micro -> haiku-4.5 - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 

> NEEDS REVIEW. Items stolen from house while it was empty for about 6 hours. Sliding door in lounge was open.
> 
> Assessment: The claim needs review as the policy covers theft with visible evidence of forcible entry but the incident lacks this detail. Clause 6.2 requires visible evidence of forced entry which is not mentioned.
> 
> Policy sections: Theft
> 
> Next action: Request more details from the claimant regarding the nature of the entry.

### nova-micro -> haiku-4.5 - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Hijacking of vehicle in Fourways, car keys and phone taken, vehicle not found.
> 
> Assessment: The claim is likely not covered due to the absence of a tracking device as required by section 4.2 of the policy. The policy explicitly states that if the tracking device was not fitted and operational, the claim will not be paid.
> 
> Policy sections: Theft and Hijacking; Theft and Hijacking
> 
> Next action: Request information on whether a tracking device was fitted and operational at the time of the incident.

### nova-micro -> haiku-4.5 - `claims/claim-s6-home-surge.txt`

- Field misses: claim_type; verdict: NEEDS REVIEW (differs from expected); escalated (rule_flags); guardrail: NONE 
- Validation: [warning] claim_type: Claim type 'other' does not match 'home' policy

> NEEDS REVIEW. Power surge on 14/09/2026 caused damage to fridge-freezer compressor, washing machine, Wi-Fi router, and loss of food in freezer.
> 
> Assessment: The policy covers physical damage to appliances caused by power surge if connected to surge protection devices. However, the claim includes loss of food, which is explicitly excluded. The policy also excludes loss of data and software damage. Critical facts are missing: whether each appliance was connected to a surge protection device at the time of the incident, and whether the Wi-Fi router damage involves data/software loss. The claim amount (R13,800) exceeds the R1,500 excess but falls within the R250,000 limit.
> 
> Policy sections: Power Surge Extension (POL-760827); Power Surge Extension (POL-760827); Exclusions (POL-760827)
> 
> Next action: Obtain evidence that each appliance was connected to a surge protection device. Separate the claim into appliance damage (potentially covered) and food loss (excluded). Clarify whether Wi-Fi router damage includes data/software loss.

### nova-micro -> haiku-4.5 - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Vehicle slid and hit the back of another vehicle in heavy rain on R101 near Pretoria North.
> 
> Assessment: The incident likely falls under exclusion 5.4 as roadworthiness was not maintained due to weather conditions. The policy does not cover damage where the vehicle was not roadworthy and that condition caused or contributed to the loss.
> 
> Policy sections: Exclusions
> 
> Next action: Await further details on vehicle roadworthiness prior to final decision.

### nova-micro -> haiku-4.5 - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (matches expected); guardrail: NONE 

> LIKELY NOT COVERED. Burglary occurred between 07:30 and 17:15 on Tuesday 27 October 2026. The intruder cut the burglar bars on the guest bathroom window and entered the house.
> 
> Assessment: The policy has a security condition (Section 8.2) requiring external doors and windows to be fitted with burglar bars or security gates and locked when the home is unoccupied. The incident involved the intruder cutting the burglar bars to gain entry, thus breaching this condition.
> 
> Policy sections: Security Conditions
> 
> Next action: Notify the claimant that the claim is likely not covered due to breach of security conditions.

### nova-lite -> haiku-4.5 - `claims/claim-001-auto.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Maria Okafor was hit from behind at a red light, damaging her car's rear bumper, boot lid, and left tail light.
> 
> Assessment: The collision is covered under 'Collision with another vehicle or object'. However, the claim needs review to ensure all claim requirements are met, such as the police report and repair estimate.
> 
> Policy sections: Claim Requirements (POL-100234); Covered Perils (POL-100234)
> 
> Next action: Verify the police report and repair estimate are provided before proceeding.

### nova-lite -> haiku-4.5 - `claims/claim-002-home.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. The claim involves a burst supply pipe under the kitchen sink.
> 
> Assessment: The policy covers sudden and accidental discharge of water from plumbing, but the cause of the burst is not specified. We need to review the incident to determine if it qualifies as sudden and accidental.
> 
> Policy sections: Covered Perils (POL-200871)
> 
> Next action: Request additional information from the claimant regarding the cause of the burst pipe.

### nova-lite -> haiku-4.5 - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (rule_flags); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Quote attributed to 'Baggage and Personal Items' is not in that section: 'Lost, stolen or damaged baggage is covered up to $1,500 per trip, with a maximum'

> NEEDS REVIEW. Claimant's suitcase was stolen from hotel lobby in Lisbon on 22/07/2026 and she fell on tram steps on 24/07/2026 requiring hospital treatment.
> 
> Assessment: The baggage theft claim appears covered as police were notified same evening (within 24 hours) and a report was provided. However, the total claim of $6,800 exceeds the policy limit of $5,000 and the baggage sublimit of $1,500. The medical claim for hospital treatment is covered under Emergency Medical up to the policy limit. The claims handler must verify: (1) itemized medical bills and doctor's report; (2) the police report details; (3) which items were stolen and their individual values to apply the $500 per-item cap; (4) how to allocate the $5,000 limit between baggage and medical expenses.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Emergency Medical (POL-300552); Exclusions (POL-300552)
> 
> Next action: Request itemized medical bills, doctor's report, and police report. Obtain detailed inventory of stolen items with values to apply per-item limits. Clarify claim breakdown between baggage and medical to allocate within $5,000 policy limit.

### nova-lite -> haiku-4.5 - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 

> LIKELY COVERED. Vehicle damaged by hailstorm on 14 November 2026 at Irene Village Mall parking.
> 
> Assessment: The incident occurred within the coverage period and the policy covers damage caused by hailstorm as per section 2.3 of the Covered Perils. The incident date is within the 30-day notification period as per section 7.1 of the Claims.
> 
> Policy sections: Covered Perils; Claims
> 
> Next action: Verify the incident date and notify the claimant that the claim is likely covered.

### nova-lite -> haiku-4.5 - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 

> NEEDS REVIEW. A burst geyser caused water damage to the passage and lounge ceilings.
> 
> Assessment: The policy does not explicitly cover burst geysers. However, the claim needs further review to determine if the damage is due to wear and tear or a sudden event.
> 
> Policy sections: Exclusions (POL-720318)
> 
> Next action: Request a plumber's report to determine the cause of the burst geyser.

### nova-lite -> haiku-4.5 - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Thabo Molefe claims his vehicle hit a concrete barrier after swerving to avoid a minibus taxi that pulled out without indicating.
> 
> Assessment: The policy requires reporting the accident and prohibits admitting liability without consent. However, the cause of the accident is disputed as it involves another driver's actions.
> 
> Policy sections: Claims (POL-730441)
> 
> Next action: Request additional information about the incident and the other driver's actions.

### nova-lite -> haiku-4.5 - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 

> NEEDS REVIEW. Items stolen from house while on a family wedding trip.
> 
> Assessment: The policy covers theft of the contents of the home following unlawful entry, but the claimant did not report the theft to the SAPS within 48 hours as required by the policy. The cause of the loss is not disputed, but the claimant's failure to report the theft within the specified time frame needs review.
> 
> Policy sections: Theft (POL-740562); Claims (POL-740562)
> 
> Next action: Review the claimant's report for any evidence of reporting the theft to the SAPS within 48 hours and request additional information if necessary.

### nova-lite -> haiku-4.5 - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Hijacking of the claimant's vehicle in the driveway of their complex in Fourways, Johannesburg.
> 
> Assessment: The policy covers theft or hijacking of the insured vehicle, but the policy requires the tracking device to be fitted and operational at the date of loss. The provided information does not confirm if the tracking device was operational at the time of the incident.
> 
> Policy sections: Theft and Hijacking (POL-750690); Theft and Hijacking (POL-750690)
> 
> Next action: Request the claimant to provide evidence that the tracking device was operational at the time of the hijacking.

### nova-lite -> haiku-4.5 - `claims/claim-s6-home-surge.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (citation_check); guardrail: NONE 

> NEEDS REVIEW. Zanele Ndlovu claims R13,800 for damage to electrical and electronic appliances from a power surge on 14 September 2026.
> 
> Assessment: The policy covers power surge damage to appliances, but only if they were connected to a surge protection device at the time. The claim falls within the coverage period and amount. However, the critical fact—whether the damaged appliances were connected to a surge protector or whole-house arrester—is not documented. This must be verified before determining coverage eligibility.
> 
> Policy sections: Power Surge Extension (POL-760827); Power Surge Extension (POL-760827)
> 
> Next action: Request documentation from the claimant confirming whether damaged appliances were connected to a surge protection device (plug-in surge protector or whole-house arrester installed by registered electrician) at the time of the power surge.

### nova-lite -> haiku-4.5 - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (citation_check); guardrail: NONE 

> LIKELY COVERED. On 8 November 2026, Johan Pretorius was driving his Ford Ranger on the R101 near Pretoria North in heavy rain at 80 km/h when the vehicle ahead stopped suddenly; his vehicle slid and collided with the rear of the vehicle in front.
> 
> Assessment: The incident qualifies as accidental damage caused by collision, which is a covered peril. The claimant was driving at a lawful speed within the 100 km/h zone. No exclusions apply: there is no evidence of driver misconduct, mechanical failure, lack of roadworthiness, or failure to take reasonable care. The heavy rain and sudden braking by the vehicle ahead created unavoidable circumstances. The claim amount of R112,600 is within the coverage limit of R428,000.
> 
> Policy sections: Covered Perils (POL-770915); Exclusions (POL-770915); Exclusions (POL-770915); Exclusions (POL-770915)
> 
> Next action: Obtain photographs, assessor's report, and details of the third party vehicle and driver. Verify no roadworthiness issues existed. Process claim subject to R8,000 excess and coverage limit verification.

### nova-lite -> haiku-4.5 - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (matches expected); guardrail: NONE 

> LIKELY NOT COVERED. Burglary where burglars cut burglar bars on the guest bathroom window and climbed in, turning everything over.
> 
> Assessment: The policy requires all external doors and openable windows to be fitted with burglar bars or security gates, and locked when the Home is left unoccupied. The incident description indicates that the burglars cut the burglar bars, which violates the security conditions.
> 
> Policy sections: Security Conditions (POL-780136)
> 
> Next action: Request the claimant to provide evidence that the burglar bars were in place and locked before the incident.

### nova-micro -> haiku-4.5 (all) - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 

> LIKELY COVERED. Maria Okafor's vehicle was struck from behind at a red light, causing damage to the rear bumper, boot lid, and left tail light.
> 
> Assessment: The incident qualifies as a collision with another vehicle, which is explicitly covered. The claim amount of $3,840.50 exceeds the $2,000 threshold requiring a police report. The other driver admitted fault. Assuming a police report number and repair estimate are provided, the claim should be paid at the approved repair shop cost less the $500 deductible.
> 
> Policy sections: Covered Perils (POL-100234); Covered Perils (POL-100234); Claim Requirements (POL-100234)
> 
> Next action: Obtain police report number and repair estimate. Verify incident was reported within 30 days of August 14, 2026. Process payment at approved repair shop cost minus $500 deductible, up to $25,000 limit.

### nova-micro -> haiku-4.5 (all) - `claims/claim-002-home.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 

> LIKELY COVERED. Supply pipe under kitchen sink burst on 2026-10-03, causing water damage to kitchen and hallway.
> 
> Assessment: The burst pipe constitutes a sudden, unexpected discharge of water rather than continuous leakage. This falls outside the exclusion for "water that leaked or seeped continuously over weeks or months." The incident date (2026-10-03) falls within the coverage period (2026-03-01 to 2027-02-28). The claim amount ($4,250) exceeds the deductible ($1,000) but is within the coverage limit ($50,000).
> 
> Policy sections: Exclusions (POL-200871)
> 
> Next action: Request claimant provide photos of damage, itemised contractor invoices, and confirmation of discovery date. Verify water supply was shut off to prevent further damage. Process claim subject to $1,000 deductible.

### nova-micro -> haiku-4.5 (all) - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (forced); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00

> NEEDS REVIEW. Suitcase stolen from hotel lobby in Lisbon and fall on tram steps requiring hospital treatment on 2026-07-22.
> 
> Assessment: The stolen suitcase may be covered under baggage theft provisions (up to $500 per item), but the claim amount of $6,800 significantly exceeds the policy's $5,000 overall coverage limit and $1,500 baggage limit. The hospital treatment from the tram fall appears to be a separate medical claim not addressed in the baggage section. Police report requirement must be verified. The claim requires clarification on what items were in the suitcase, whether a police report was filed, and whether medical expenses are covered under a separate section.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Baggage and Personal Items (POL-300552); Exclusions (POL-300552)
> 
> Next action: Verify police report was filed within 24 hours. Obtain itemized list of stolen contents with values. Clarify whether medical expenses are covered under a separate policy section. Determine applicable coverage limits and deductible application.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 

> LIKELY COVERED. Hailstorm damage to bonnet, roof, boot lid, and cracked panoramic sunroof glass on 2026-11-14.
> 
> Assessment: Hail damage is explicitly covered under Covered Perils. The incident involves both glass and other parts damaged in the same event, so the Basic Excess of R6,500 applies once per the Excess clause. The claim falls within the coverage period and limit. No exclusions apply—this is not wear and tear, mechanical breakdown, or driver misconduct.
> 
> Policy sections: Covered Perils (POL-710204); Excess (POL-710204)
> 
> Next action: Approve claim subject to: (1) verification that notification occurred within 30 days; (2) receipt of photographs and repairer's quote; (3) damage assessment by appointed assessor before repairs; (4) deduction of R6,500 Basic Excess from settlement.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (forced); guardrail: NONE 

> LIKELY COVERED. Geyser burst on 2026-09-08 causing water damage to passage and lounge ceilings.
> 
> Assessment: The geyser failure appears to be a sudden and unforeseen event causing damage to other building property. While exclusion 4.3(b) applies to damage from item failure, it permits coverage for resulting damage to other property unless the claimant knew of the defect beforehand or it continued for more than 14 days. No evidence suggests prior knowledge or prolonged defect. The claim amount (R38,150) is within the R1,450,000 limit and exceeds the R3,000 excess.
> 
> Policy sections: Exclusions (POL-720318)
> 
> Next action: Request plumber's report on geyser failure cause, photographs of damage, itemised repair invoices, and confirmation that claimant had no prior knowledge of geyser defects per section 8.1.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Quote attributed to 'Exclusions' is not in that section: 'arising from Your failure to take reasonable care, which includes: leaving the v'

> LIKELY COVERED. Claimant's vehicle struck a concrete barrier after swerving to avoid a minibus taxi that pulled out without indicating, causing damage to the vehicle.
> 
> Assessment: The incident is an accident-related loss covered under the policy. The claimant took reasonable care by swerving to avoid collision and reported the accident promptly to the insurer and SAPS. No exclusions apply: the loss was caused by an accident (not wear/tear or mechanical failure), the driver conduct exclusions do not apply (no evidence of unlicensed driving, impairment, or recklessness), and this was not racing or hire use. The claim amount of R96,400 is within the R215,000 coverage limit.
> 
> Policy sections: Exclusions (POL-730441); Exclusions (POL-730441); Claims (POL-730441)
> 
> Next action: Obtain the repairer's quote from Pretoria Collision Centre, verify SAPS case details (CAS 214/10/2026), request any available tracker/telematics data, and process the claim subject to the R5,500 excess.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); escalated (forced); guardrail: NONE 

> LIKELY NOT COVERED. Items stolen from house while it was empty for about 6 hours; sliding door in lounge was open.
> 
> Assessment: The claim fails the forced entry requirement. While Special Condition 3 waives the forced entry requirement for unoccupied homes, it only applies when the home is unoccupied for less than 24 consecutive hours. The 6-hour absence qualifies, but the open sliding door indicates no forcible entry occurred. Section 6.2 requires "visible evidence of forcible and violent entry" for theft coverage, and an open door does not satisfy this requirement.
> 
> Policy sections: Theft (POL-740562); Schedule (POL-740562)
> 
> Next action: Contact claimant to clarify whether there is evidence of forcible entry beyond the open sliding door. Request SAPS case number and stolen items list per section 8.1 to support any investigation.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 

> NEEDS REVIEW. Hijacking of vehicle in Fourways on 2026-10-21; car keys and phone taken, vehicle not recovered.
> 
> Assessment: Hijacking is covered under section 4.1. However, section 4.2 requires the tracking device to be fitted and operational at the date of loss. The claim amount (R338,500) exceeds the coverage limit (R345,000) but falls within it. Critical missing information: whether the tracking device was operational at the time of loss, and whether the claimant complied with section 9.1-9.3 conditions (SAPS notification, case number, keys documentation, investigation cooperation).
> 
> Policy sections: Theft and Hijacking (POL-750690); Theft and Hijacking (POL-750690); Claims Conditions (POL-750690)
> 
> Next action: Verify tracking device was fitted and operational at loss date. Obtain SAPS case number, documentation of keys provided, and evidence of claimant cooperation with investigation. Confirm all section 9.1-9.3 conditions were met before proceeding.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s6-home-surge.txt`

- Field misses: claim_type; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [warning] claim_type: Claim type 'other' does not match 'home' policy

> NEEDS REVIEW. Power surge on 14/09/2026 damaged fridge-freezer compressor, washing machine, Wi-Fi router, and caused food loss.
> 
> Assessment: The policy covers physical damage to appliances caused by power surge if connected to surge protection devices. Physical damage to the fridge-freezer, washing machine, and router may be covered under section 3.1. However, food loss is explicitly excluded under section 3.3. Critical missing information: whether each appliance was connected to a surge protection device at the time of the incident, and the breakdown of the R13,800 claim between appliance damage and food loss.
> 
> Policy sections: Power Surge Extension (POL-760827); Power Surge Extension (POL-760827)
> 
> Next action: Obtain evidence that each damaged appliance was connected to a surge protection device. Request itemized claim breakdown separating appliance repair/replacement costs from food loss value. Verify appliance damage is not wear and tear or pre-existing breakdown.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (forced); guardrail: NONE 

> LIKELY COVERED. Vehicle slid and hit the back of another vehicle in heavy rain on R101 near Pretoria North on 2026-11-08.
> 
> Assessment: The incident qualifies as accidental damage caused by collision with another vehicle, which is a covered peril. The claim amount of R112,600 is within the policy limit of R428,000. No exclusions apply: the loss was not caused by driver conduct, mechanical failure, or lack of roadworthiness. The incident date falls within the coverage period (2026-06-01 to 2027-05-31).
> 
> Policy sections: Covered Perils (POL-770915); Exclusions (POL-770915); Exclusions (POL-770915)
> 
> Next action: Verify vehicle roadworthiness and driver conduct details. Confirm no mechanical issues contributed to the loss. Process claim subject to R8,000 excess.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 

> NEEDS REVIEW. Burglary at insured address on 27 October 2026 between 07:30 and 17:15; intruder cut burglar bars on guest bathroom window and stole television, sound bar, laptop, and jewellery valued at R41,000.
> 
> Assessment: Claim meets basic requirements: SAPS attended (CAS 118/10/2026), theft reported, and loss occurred during coverage period. However, security warranty compliance must be verified. Policy requires burglar bars to be "fitted with burglar bars or security gates, and locked when the Home is left unoccupied" (8.2). The intruder cut the bars, suggesting they were present but potentially not locked or inadequately secured. Alarm status and service records must be confirmed to satisfy clause 8.1 and 8.3 requirements.
> 
> Policy sections: Security Conditions (POL-780136); Security Conditions (POL-780136); Claims (POL-780136)
> 
> Next action: Obtain alarm company service records and current status report. Confirm burglar bars were locked at time of incident. Request proof of ownership for stolen items and verify claim amount against contents sum insured (R380,000 limit).

### nova-lite -> haiku-4.5 (all) - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 

> LIKELY COVERED. Maria Okafor's vehicle was struck from behind at a red light, causing damage to the rear bumper, boot lid, and left tail light. The other driver admitted fault.
> 
> Assessment: The incident qualifies as a collision with another vehicle, which is explicitly covered. The claim amount of $3,840.50 exceeds the $2,000 threshold requiring a police report. The policy covers collision damage "less the deductible" of $500. All validation checks passed. The handler must verify a police report number has been obtained and that repair estimates from approved shops are provided before processing payment.
> 
> Policy sections: Covered Perils (POL-100234); Covered Perils (POL-100234); Claim Requirements (POL-100234)
> 
> Next action: Obtain police report number and approved repair shop estimates. Verify incident occurred within policy period (2026-01-01 to 2026-12-31) and claim was reported within 30 days. Process payment at approved repair cost minus $500 deductible, up to $25,000 limit.

### nova-lite -> haiku-4.5 (all) - `claims/claim-002-home.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 

> LIKELY COVERED. Supply pipe under kitchen sink burst while claimant was asleep on October 3, 2026, causing water damage.
> 
> Assessment: The burst pipe constitutes a sudden and accidental discharge of water from plumbing, which is explicitly covered. The incident date falls within the policy period (2026-03-01 to 2027-02-28). The claim amount of $4,250 is below the $50,000 coverage limit. Coverage includes the cost of tearing out and replacing building parts needed to reach the damaged system. The claimant must provide required documentation and evidence of damage prevention steps taken.
> 
> Policy sections: Covered Perils (POL-200871); Covered Perils (POL-200871)
> 
> Next action: Request photos, itemised contractor invoices, and confirmation of the damage discovery date. Verify claimant took reasonable steps to prevent further damage such as shutting off water supply. Process claim subject to $1,000 deductible.

### nova-lite -> haiku-4.5 (all) - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (forced); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Quote attributed to 'Baggage and Personal Items' is not in that section: 'Lost, stolen or damaged baggage is covered up to $1,500 per trip, with a maximum'

> NEEDS REVIEW. Claimant's suitcase stolen from hotel lobby in Lisbon on 22/07/2026; claimant also sustained injury requiring hospital treatment on 24/07/2026.
> 
> Assessment: The baggage theft claim appears eligible: theft was reported to police same day (within 24-hour requirement) and police report should be obtainable. However, the total claim of $6,800 exceeds the policy limit of $5,000. The baggage component is capped at $1,500 per trip. The medical treatment claim requires itemised bills and doctor's report. The claims must be separated and evaluated against their respective coverage limits and documentation requirements.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Emergency Medical (POL-300552); Exclusions (POL-300552)
> 
> Next action: Obtain police report for theft claim and verify it was filed within 24 hours. Request itemised hospital bills and doctor's report for medical treatment. Separate claims by coverage type and apply respective limits. Confirm total does not exceed $5,000 policy limit.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 

> LIKELY COVERED. Vehicle damaged by hailstorm on 14 November 2026 at Irene Village Mall parking lot.
> 
> Assessment: Hail damage is explicitly covered under the policy. The incident date (14 November 2026) falls within the coverage period (1 March 2026 to 28 February 2027). The claim amount of R27,530 is within the coverage limit of R385,000. The claimant must provide photographs and a repairer's or assessor's quote as required by the claims notification procedure.
> 
> Policy sections: Covered Perils (POL-710204); Claims (POL-710204)
> 
> Next action: Request photographs of the damage and a repairer's or assessor's quote from the claimant. Arrange for damage assessment by an appointed assessor before repairs commence, unless the claimant has already obtained a quote. Verify notification was made within 30 days of the incident date.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Quote attributed to 'Exclusions' is not in that section: 'We do not pay for damage resulting from a lack of maintenance'

> NEEDS REVIEW. Burst geyser caused water damage to ceiling in passage and lounge on 8 September 2026; geyser replaced same day.
> 
> Assessment: The geyser failure appears to be sudden and unforeseen damage potentially covered under exclusion 4.3(b). However, coverage depends on whether the geyser failure resulted from wear and tear or gradual deterioration, or from a lack of maintenance. The policy requires a plumber's report on the cause of damage. Without confirmation that the failure was not due to wear and tear or lack of maintenance, and without the required plumber's report, the claim cannot be definitively assessed.
> 
> Policy sections: Exclusions (POL-720318); Exclusions (POL-720318); Exclusions (POL-720318); Claims (POL-720318)
> 
> Next action: Obtain the plumber's report on the cause of the geyser failure to determine whether it resulted from wear and tear, gradual deterioration, or lack of maintenance. Verify claimant had no prior knowledge of defects. Confirm all required documentation (photographs, invoices, plumber's report) has been provided.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 

> NEEDS REVIEW. Thabo Molefe's minibus taxi swerved to avoid a vehicle that pulled out without indicating, lost control, and struck a concrete barrier on 2026-10-02.
> 
> Assessment: The claim falls within the coverage period and policy limit (R215,000). However, the policy schedule directs review of clause 5 (Exclusions) before claiming. The incident involves a single-vehicle collision with a barrier following evasive action. Without access to the full exclusions clause and details on whether the loss qualifies as an insured peril under the auto policy, coverage cannot be confirmed. Liability determination and policy exclusions must be verified.
> 
> Policy sections: Schedule (POL-730441); Schedule (POL-730441); Schedule (POL-730441)
> 
> Next action: Obtain and review clause 5 (Exclusions) in full. Verify whether single-vehicle collision with barrier is covered under the policy. Confirm incident details and obtain accident report from SAPS if available. Request photographs and repairer's quote per clause 8.1.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (forced); guardrail: NONE 

> NEEDS REVIEW. Items stolen from Ayesha Patel's house during a family wedding trip on 2026-10-17.
> 
> Assessment: The policy covers theft following unlawful entry with visible evidence of forcible and violent entry or exit. The claim meets the coverage period and amount is within limits. However, critical facts are missing: whether there was forcible entry, whether SAPS was notified with a case number, and the specific items stolen (which may trigger sub-limits for cash, jewellery, watches or furs). The claimant must provide proof of ownership and a SAPS case number to proceed.
> 
> Policy sections: Theft (POL-740562); Theft (POL-740562); Claims (POL-740562)
> 
> Next action: Request from claimant: (1) SAPS case number and police report; (2) evidence of forcible entry; (3) itemized list of stolen goods with proof of ownership; (4) clarify if any items are cash, jewellery, watches or furs to apply sub-limits.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 

> NEEDS REVIEW. Hijacking of vehicle in driveway of residential complex in Fourways, Johannesburg on 2026-10-21.
> 
> Assessment: Hijacking is covered under the policy, and the claim amount (R338,500) is within the coverage limit (R345,000). However, coverage is conditional on the tracking device being "fitted and operational at the date of loss." The validation notes indicate no issues, but confirmation that the tracking device was operational at the time of loss is critical. Additionally, compliance with reporting requirements (SAPS notification, case number, keys, and cooperation) must be verified before payment.
> 
> Policy sections: Theft and Hijacking (POL-750690); Theft and Hijacking (POL-750690); Claims Conditions (POL-750690); Claims Conditions (POL-750690)
> 
> Next action: Verify tracking device was fitted and operational on loss date. Obtain SAPS case number, confirm key status, and document claimant cooperation with investigation. Confirm all reporting requirements were met before authorizing payment.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s6-home-surge.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 

> NEEDS REVIEW. Damage to electrical and electronic appliances from a power surge on 14 September 2026.
> 
> Assessment: The policy covers physical damage from power surges provided the appliance was connected to a surge protection device at the time. The claim falls within the coverage period and amount. However, coverage depends on whether the damaged appliance(s) were connected to a surge protection device (plug-in protector or whole-house arrester) at the time of the surge. This critical fact is not documented in the claim details.
> 
> Policy sections: Power Surge Extension (POL-760827); Power Surge Extension (POL-760827); Power Surge Extension (POL-760827)
> 
> Next action: Obtain detailed information from the claimant about which appliances were damaged and confirm whether each was connected to a surge protection device at the time of the incident.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (forced); guardrail: NONE 

> LIKELY COVERED. On 8 November 2026, Johan Pretorius was driving his Ford Ranger on the R101 near Pretoria North in heavy rain at 80 km/h when the vehicle ahead stopped suddenly; his vehicle slid and collided with the rear of the vehicle in front.
> 
> Assessment: The incident qualifies as accidental damage caused by collision, which is a covered peril. The claimant was driving at a lawful speed within the 100 km/h zone. No exclusions apply: there is no evidence of driver misconduct, mechanical failure, lack of roadworthiness, or failure to take reasonable care. The heavy rain and sudden braking by the vehicle ahead are external factors beyond the claimant's control. The claim amount of R112,600 is within the coverage limit of R428,000.
> 
> Policy sections: Covered Perils (POL-770915); Exclusions (POL-770915); Exclusions (POL-770915); Exclusions (POL-770915)
> 
> Next action: Obtain photographs, assessor's report, and details of the third party vehicle and driver. Verify the claimant's driving record and confirm no mechanical issues contributed to the loss. Process the claim subject to the R8,000 excess.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 

> NEEDS REVIEW. Burglary where burglars cut burglar bars on guest bathroom window and climbed in, ransacking the home.
> 
> Assessment: The claim potentially qualifies under Covered Peril 2.2 (theft following forcible and violent entry evidenced by visible damage). The cut burglar bars constitute visible damage and forcible entry. However, Security Condition 8.1 requires the burglar alarm to be "in working order and fully armed whenever the Home is left unoccupied," with non-compliance resulting in automatic denial of theft claims. The handler must verify whether the alarm was armed and operational at the time of the burglary.
> 
> Policy sections: Covered Perils (POL-780136); Security Conditions (POL-780136)
> 
> Next action: Obtain confirmation from claimant regarding alarm status (armed/disarmed) and operational condition at time of incident. Request alarm service records to verify maintenance compliance under Condition 8.3.
