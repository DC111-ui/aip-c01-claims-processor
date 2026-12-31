# Model comparison

| Model | Field accuracy | Verdict agreement | Hard-claim verdicts | Flags exact | Flag precision | Flag recall | Citations valid | Escalated | Mean latency | Cost / claim | Cost / 10k claims |
|---|---|---|---|---|---|---|---|---|---|---|---|
| nova-lite -> haiku-4.5 (all) | 100% | 55% | 29% of 7 | 100% | 100% | 100% | 0% | 100% | 3,096 ms | $0.00365 | $36.45 |
| nova-lite -> haiku-4.5 | 100% | 55% | 29% of 7 | 100% | 100% | 100% | 0% | 100% | 4,128 ms | $0.00367 | $36.68 |
| haiku-4.5 | 100% | 55% | 29% of 7 | 100% | 100% | 100% | 0% | 0% | 3,554 ms | $0.00605 | $60.52 |
| nova-micro | 98% | 55% | 43% of 7 | 91% | 50% | 100% | 73% | 0% | 1,540 ms | $0.00011 | $1.14 |
| nova-lite | 100% | 45% | 57% of 7 | 100% | 100% | 100% | 9% | 0% | 2,122 ms | $0.00019 | $1.95 |
| nova-micro -> haiku-4.5 (all) | 98% | 45% | 14% of 7 | 91% | 50% | 100% | 0% | 100% | 2,958 ms | $0.00359 | $35.94 |
| nova-micro -> haiku-4.5 | 98% | 36% | 14% of 7 | 91% | 50% | 100% | 64% | 36% | 2,202 ms | $0.00140 | $13.96 |

## Cost range: nova-micro escalating to haiku-4.5

Both ends are measured on every claim. Observed escalation rate in the cascade: 36%.

| Escalation rate | Cost / claim | Cost / 10k claims | Saving vs strong model only |
|---|---|---|---|
| 0% | $0.00011 | $1.14 | 98% |
| 10% | $0.00046 | $4.62 | 92% |
| 25% | $0.00098 | $9.84 | 84% |
| 50% | $0.00185 | $18.54 | 69% |
| 75% | $0.00272 | $27.24 | 55% |
| 100% | $0.00359 | $35.94 | 41% |

## Cost range: nova-lite escalating to haiku-4.5

Both ends are measured on every claim. Observed escalation rate in the cascade: 100%.

| Escalation rate | Cost / claim | Cost / 10k claims | Saving vs strong model only |
|---|---|---|---|
| 0% | $0.00019 | $1.95 | 97% |
| 10% | $0.00054 | $5.40 | 91% |
| 25% | $0.00106 | $10.57 | 83% |
| 50% | $0.00192 | $19.20 | 68% |
| 75% | $0.00278 | $27.83 | 54% |
| 100% | $0.00365 | $36.45 | 40% |

## Per-claim results

### haiku-4.5 - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Claim Requirements (POL-100234)', which is not a section of this policy

> LIKELY COVERED. Vehicle hit from behind at red light, causing damage to rear bumper, boot lid and left tail light; other driver admitted fault.
> 
> Assessment: The incident qualifies as a collision with another vehicle, which is explicitly covered. The claim amount of $3,840.50 exceeds the $2,000 threshold requiring a police report. The loss falls within the $25,000 coverage limit and will be subject to the $500 deductible. All claim requirements must be satisfied before payment.
> 
> Policy sections: Covered Perils (POL-100234); Covered Perils (POL-100234); Claim Requirements (POL-100234)
> 
> Next action: Obtain police report number, verify repair estimates from approved shops, confirm incident reported within 30 days, and collect photos before processing payment of $3,340.50 (claim amount less $500 deductible).

### haiku-4.5 - `claims/claim-002-home.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-200871)', which is not a section of this policy; [error] citations: Cites 'Covered Perils (POL-200871)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-200871)', which is not a section of this policy

> LIKELY COVERED. Supply pipe under kitchen sink burst on 2026-10-03, causing approximately one inch of water across kitchen and hallway, requiring plumbing repair, water extraction, floor and cabinet replacement.
> 
> Assessment: The burst supply pipe constitutes a sudden and accidental discharge of water from plumbing, which is explicitly covered. The policy covers both the cost of replacing the damaged plumbing system and the cost of tearing out and replacing building parts needed to reach it. The damage does not fall within exclusions for continuous leaks, flood, or wear and tear. Claim amount of $4,250 is well below the $50,000 limit and subject to the $1,000 deductible.
> 
> Policy sections: Covered Perils (POL-200871); Covered Perils (POL-200871); Exclusions (POL-200871)
> 
> Next action: Request itemised contractor invoices, photos of damage, and confirmation of discovery date to verify claim details and process payment subject to $1,000 deductible.

### haiku-4.5 - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Cites 'Baggage and Personal Items (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Emergency Medical (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-300552)', which is not a section of this policy

> NEEDS REVIEW. Suitcase stolen from hotel lobby during check-in in Lisbon on 22/07/2026, and fall on tram steps on 24/07/2026 requiring hospital emergency treatment.
> 
> Assessment: The claim involves two separate incidents. The baggage theft may be covered up to $500 per item if a police report is provided within 24 hours. The emergency medical treatment is covered up to the policy limit. However, the total claim of $6,800 exceeds the $5,000 coverage limit. Critical facts are missing: whether a police report was filed for the theft, itemized medical bills, treating doctor's report, and breakdown of claimed amounts for each incident. These must be verified before determining coverage eligibility.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Emergency Medical (POL-300552); Exclusions (POL-300552)
> 
> Next action: Request police report for theft, itemized medical bills, treating doctor's report, and breakdown of claim amounts for each incident. Verify 24-hour police reporting requirement was met. Determine applicable coverage limits and deductible application.

### haiku-4.5 - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-710204)', which is not a section of this policy; [error] citations: Cites 'Excess (POL-710204)', which is not a section of this policy

> LIKELY COVERED. Vehicle damaged by hailstorm at Irene Village Mall parking lot, with hail denting bonnet, roof, boot lid and cracking panoramic sunroof glass.
> 
> Assessment: Hail damage is explicitly covered under the policy. The incident falls squarely within "Fire, lightning, explosion, storm, hail, flood and windstorm" perils. Multiple parts damaged in the same event trigger one claim with the Basic Excess applied once, as per the Excess clause. The claim amount of R27,530 is within the R385,000 coverage limit.
> 
> Policy sections: Covered Perils (POL-710204); Excess (POL-710204)
> 
> Next action: Verify claimant has notified within 30 days of 14 November 2026. Request photographs and repairer's quote per Claims section 7.1. Arrange damage assessment before repairs commence. Apply R6,500 Basic Excess to settlement.

### haiku-4.5 - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions (POL-720318)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-720318)', which is not a section of this policy

> NEEDS REVIEW. Geyser split along lower seam on 2026-09-08 at 02:30, causing water damage to passage and lounge ceilings; geyser replaced same day.
> 
> Assessment: The geyser failure appears to result from wear and tear or gradual deterioration, which is excluded under 4.3(a). However, 4.3(b) provides an exception: where item failure causes sudden and unforeseen damage to other building property, coverage applies unless the claimant knew of the defect beforehand or it continued over 14 days. The claim qualifies for the exception if the geyser failure was sudden/unforeseen and the claimant had no prior knowledge. Critical facts needed: Was the split sudden or gradual? Did claimant know of any prior geyser issues?
> 
> Policy sections: Exclusions (POL-720318); Exclusions (POL-720318)
> 
> Next action: Obtain plumber's report on geyser failure cause and timeline. Confirm whether split was sudden/unforeseen and whether claimant had prior knowledge of geyser defects. Verify claim documentation per section 8.1 requirements.

### haiku-4.5 - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Schedule (POL-730441)', which is not a section of this policy; [error] citations: Cites 'Schedule (POL-730441)', which is not a section of this policy; [error] citations: Cites 'Schedule (POL-730441)', which is not a section of this policy; [error] citations: Cites 'Claims (POL-730441)', which is not a section of this policy

> NEEDS REVIEW. Vehicle collision on R55 northbound near Olievenhoutbosch off-ramp when claimant swerved to avoid minibus taxi that pulled out without indicating, lost control and struck concrete barrier.
> 
> Assessment: The claim falls within the coverage period (2026-04-01 to 2027-03-31) and claim amount (R96,400) is within the coverage limit (R215,000). However, the policy schedule directs claimant to "read clause 5 (Exclusions) before You claim," which is not provided. The incident involves potential third-party liability (minibus taxi) and loss of control, requiring verification that no exclusions apply and that the claimant followed proper reporting procedures.
> 
> Policy sections: Schedule (POL-730441); Schedule (POL-730441); Schedule (POL-730441); Claims (POL-730441)
> 
> Next action: Obtain clause 5 (Exclusions) and verify it does not apply. Confirm claimant reported to SAPS and provided required documentation (photographs, repairer's quote, tracker report). Verify claimant did not admit liability without insurer consent.

### haiku-4.5 - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Theft (POL-740562)', which is not a section of this policy; [error] citations: Cites 'Schedule (POL-740562)', which is not a section of this policy; [error] citations: Cites 'Theft (POL-740562)', which is not a section of this policy

> NEEDS REVIEW. Theft from house while claimant was away. Sliding door in lounge found open; police indicated door was not fully locked. Items stolen: laptop (R16,500), television (R11,200), handbag with jewellery (R7,300).
> 
> Assessment: Claim hinges on whether "visible evidence of forcible and violent entry" exists. Policy requires this under clause 6.2, but Special Condition 3 waives this requirement when home is unoccupied for less than 24 hours. The unlocked sliding door may not constitute "forcible and violent entry" under clause 6.2. Jewellery value (R7,300) falls within the R25,000 limit under clause 6.3. Verification needed: duration of absence, nature of door damage, and police report details.
> 
> Policy sections: Theft (POL-740562); Schedule (POL-740562); Theft (POL-740562)
> 
> Next action: Obtain police report to confirm duration of absence and assess whether door damage constitutes "forcible and violent entry." Verify if absence was under 24 hours to invoke Special Condition 3 waiver. Request proof of ownership for all items.

### haiku-4.5 - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Theft and Hijacking (POL-750690)', which is not a section of this policy; [error] citations: Cites 'Theft and Hijacking (POL-750690)', which is not a section of this policy; [error] citations: Cites 'Schedule (POL-750690)', which is not a section of this policy

> NEEDS REVIEW. Vehicle hijacked at gunpoint in driveway of complex in Fourways on 2026-10-21; two men with firearm took car keys and phone and drove off in Haval vehicle.
> 
> Assessment: The claim falls within covered perils (hijacking). However, coverage is contingent on the tracking device being "fitted and operational at the date of loss." The policy requires verification that Sentinel Track's device was active at the time of the hijacking. The claim amount (R338,500) exceeds the coverage limit (R345,000) but is within policy limits. The applicable excess is 10% of claim (R33,850) or minimum R7,500, whichever is greater. Confirmation of tracking device operational status is essential before approval.
> 
> Policy sections: Theft and Hijacking (POL-750690); Theft and Hijacking (POL-750690); Schedule (POL-750690)
> 
> Next action: Verify with Sentinel Track that the approved tracking device was fitted and operational on 2026-10-21. Request SAPS case number and confirmation of vehicle non-recovery. Confirm claimant cooperation with investigation before proceeding to settlement.

### haiku-4.5 - `claims/claim-s6-home-surge.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Power Surge Extension (POL-760827)', which is not a section of this policy; [error] citations: Cites 'Power Surge Extension (POL-760827)', which is not a section of this policy; [error] citations: Cites 'Claims (POL-760827)', which is not a section of this policy

> NEEDS REVIEW. Power surge damage to fridge-freezer, washing machine, and Wi-Fi router following municipal substation fault, with food spoilage in freezer.
> 
> Assessment: The Power Surge Extension covers physical damage to appliances caused by power surge, provided they were connected to surge protection devices. Coverage is available for the appliances themselves. However, the policy explicitly excludes "loss of food or other perishable goods," which bars the food spoilage claim. Critical facts are missing: whether each damaged appliance was connected to a surge protection device at the time of the incident, and the breakdown of the R13,800 claim between appliance damage and food loss.
> 
> Policy sections: Power Surge Extension (POL-760827); Power Surge Extension (POL-760827); Claims (POL-760827)
> 
> Next action: Request evidence that each appliance was connected to a surge protection device. Obtain itemized claim breakdown separating appliance damage from food spoilage. Require qualified technician report confirming power surge as cause.

### haiku-4.5 - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-770915)', which is not a section of this policy; [error] citations: Cites 'Schedule (POL-770915)', which is not a section of this policy

> LIKELY COVERED. Vehicle collision on R101 near Pretoria North in heavy rain where claimant's Ranger slid on wet road and struck the vehicle ahead that had stopped abruptly.
> 
> Assessment: The loss falls within covered perils as "Accidental damage caused by collision, overturning or impact with an object or vehicle." The incident is a collision with another vehicle. No exclusions apply: the accident appears to result from weather conditions rather than driver conduct, mechanical failure, or lack of roadworthiness. The claim amount of R112,600 is within the R428,000 coverage limit. The R8,000 excess applies.
> 
> Policy sections: Covered Perils (POL-770915); Schedule (POL-770915)
> 
> Next action: Obtain photographs, assessor's report, and details of the third party vehicle as required by Claims section 8.1. Verify vehicle roadworthiness and confirm no driver conduct issues. Process claim subject to R8,000 excess.

### haiku-4.5 - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Security Conditions (POL-780136)', which is not a section of this policy; [error] citations: Cites 'Security Conditions (POL-780136)', which is not a section of this policy; [error] citations: Cites 'Claims (POL-780136)', which is not a section of this policy

> NEEDS REVIEW. Burglary at residence on 2026-10-27 between 07:30 and 17:15 where burglar cut burglar bars on guest bathroom window and stole television, sound bar, laptop, and jewellery.
> 
> Assessment: The claim appears to fall within the policy's theft coverage, and no exclusions directly apply. However, Security Condition 8.1 requires the burglar alarm to be "in working order and fully armed whenever the Home is left unoccupied," with non-compliance resulting in automatic denial of theft claims. The incident description does not confirm whether the alarm was armed or operational during the daytime burglary. Additionally, Condition 8.2 requires burglar bars to be locked; the bars were cut but no confirmation exists that they were locked beforehand.
> 
> Policy sections: Security Conditions (POL-780136); Security Conditions (POL-780136); Claims (POL-780136)
> 
> Next action: Obtain confirmation from claimant regarding alarm status (armed/operational) during the incident. Request SAPS case number, proof of ownership, alarm company report, and confirmation that burglar bars were locked at time of burglary.

### nova-lite - `claims/claim-001-auto.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Claim Requirements (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy

> NEEDS REVIEW. Maria Okafor was rear-ended at a red light, damaging her car's rear bumper, boot lid, and left tail light.
> 
> Assessment: The collision is covered, but the claim needs review to determine if the repair cost exceeds the deductible and if all claim requirements are met.
> 
> Policy sections: Claim Requirements (POL-100234); Covered Perils (POL-100234)
> 
> Next action: Verify repair cost, obtain police report, and ensure all claim requirements are fulfilled.

### nova-lite - `claims/claim-002-home.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-200871)', which is not a section of this policy

> NEEDS REVIEW. James Whitfield claims a burst supply pipe under the kitchen sink caused water damage.
> 
> Assessment: The claim needs review because the policy does not explicitly mention coverage for burst pipes under the sink. However, it does cover 'sudden and accidental discharge of water from plumbing', which could potentially include burst pipes. Further investigation is needed to confirm if the burst pipe falls under this coverage.
> 
> Policy sections: Covered Perils (POL-200871)
> 
> Next action: Investigate if the burst pipe incident falls under 'sudden and accidental discharge of water from plumbing'.

### nova-lite - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Cites 'Baggage and Personal Items (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Emergency Medical (POL-300552)', which is not a section of this policy

> NEEDS REVIEW. Suitcase theft and medical treatment claim
> 
> Assessment: The claim amount exceeds the coverage limit. The theft claim needs verification if it falls within the policy limits for stolen baggage. The medical treatment claim needs verification if it falls within the policy limits for emergency medical treatment.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Emergency Medical (POL-300552)
> 
> Next action: Verify the claim amount against policy limits and ensure all required documentation is provided.

### nova-lite - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-710204)', which is not a section of this policy; [error] citations: Cites 'Claims (POL-710204)', which is not a section of this policy

> NEEDS REVIEW. Vehicle damaged by hailstorm on 14 November 2026 at Irene Village Mall parking.
> 
> Assessment: The incident occurred within the coverage period, but the policy requires notification within 30 days, which is not confirmed in the provided information.
> 
> Policy sections: Covered Perils (POL-710204); Claims (POL-710204)
> 
> Next action: Verify the notification date and confirm if the claim was reported within 30 days of the incident.

### nova-lite - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); verdict downgraded by the guard; guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions (POL-720318)', which is not a section of this policy; [warning] verdict: LIKELY NOT COVERED had no verified quote, downgraded to NEEDS REVIEW

> NEEDS REVIEW. A burst geyser caused water damage to the claimant's home.
> 
> Assessment: The policy explicitly excludes damage from a burst geyser, which is a common cause of water damage.
> 
> Policy sections: Exclusions (POL-720318)
> 
> Next action: Review the incident details and notify the claimant of the likely non-coverage.

### nova-lite - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Claims (POL-730441)', which is not a section of this policy

> NEEDS REVIEW. Thabo Molefe claims his car hit a concrete barrier after swerving to avoid a minibus taxi that pulled out without indicating.
> 
> Assessment: The policy requires reporting the accident and prohibits admitting liability without consent. However, the cause of the accident is disputed as it involves another driver's actions.
> 
> Policy sections: Claims (POL-730441)
> 
> Next action: Request additional details on the incident from the claimant and verify the cause of the accident with the police report.

### nova-lite - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Theft of the contents of the Home following unlawful entry to the Home is covered.', which is not a section of this policy; [error] citations: Cites 'Theft by any person lawfully in the Home, or by a member of Your household.', which is not a section of this policy

> NEEDS REVIEW. Items stolen from house on 17 October 2026 while the family was away at a wedding.
> 
> Assessment: The theft is potentially covered under Section 6.1, but the cause of the loss is disputed as it occurred while the family was away, which could imply theft by a household member under Section 7.2.
> 
> Policy sections: Theft of the contents of the Home following unlawful entry to the Home is covered.; Theft by any person lawfully in the Home, or by a member of Your household.
> 
> Next action: Investigate the circumstances of the theft to determine if it falls under the exclusion for theft by a household member.

### nova-lite - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Cites 'Theft and Hijacking (POL-750690)', which is not a section of this policy; [error] citations: Cites 'Claims Conditions (POL-750690)', which is not a section of this policy

> NEEDS REVIEW. Hijacking of Lerato Mahlangu's vehicle in the driveway of her complex in Fourways, Johannesburg.
> 
> Assessment: The claim needs review because the policy requires the tracking device to be fitted and operational at the date of loss, but it is not confirmed if this was the case.
> 
> Policy sections: Theft and Hijacking (POL-750690); Claims Conditions (POL-750690)
> 
> Next action: Verify if the tracking device was fitted and operational at the time of the incident, and gather the SAPS case number and keys information.

### nova-lite - `claims/claim-s6-home-surge.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); verdict downgraded by the guard; guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions (POL-760827)', which is not a section of this policy; [warning] verdict: LIKELY NOT COVERED had no verified quote, downgraded to NEEDS REVIEW

> NEEDS REVIEW. Damage from power surge on 14/09/2026
> 
> Assessment: The policy does not cover loss of food or other perishable goods, which is not explicitly mentioned in the incident description but could be inferred as a potential loss from a power surge.
> 
> Policy sections: Exclusions (POL-760827)
> 
> Next action: Request additional information from the claimant to clarify if there are any perishable goods damaged and if they were connected to a surge protection device.

### nova-lite - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); verdict downgraded by the guard; guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions (POL-770915)', which is not a section of this policy; [warning] verdict: LIKELY NOT COVERED had no verified quote, downgraded to NEEDS REVIEW

> NEEDS REVIEW. Johan Pretorius's Ford Ranger slid and hit the back of a bakkie in front of him in heavy rain.
> 
> Assessment: The incident occurred due to weather conditions and the claimant's speed, which are not covered perils. The policy excludes loss or damage caused by failure to take reasonable care to avoid or minimize loss.
> 
> Policy sections: Exclusions (POL-770915)
> 
> Next action: Request the claimant to provide additional details on the weather conditions and road visibility at the time of the incident.

### nova-lite - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (matches expected); guardrail: NONE 

> LIKELY NOT COVERED. Burglary where burglars cut burglar bars on the guest bathroom window and climbed in, turning everything over.
> 
> Assessment: The policy requires all external doors and openable windows to be fitted with burglar bars or security gates, and locked when the Home is left unoccupied. Since the burglar bars were cut, this condition was not met.
> 
> Policy sections: Security Conditions
> 
> Next action: Request the claimant to provide evidence that the burglar bars were in place and locked before the incident.

### nova-micro - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 

> LIKELY COVERED. Maria Okafor was rear-ended at a red light intersection, causing damage to the rear bumper, boot lid, and left tail light.
> 
> Assessment: The incident involves a collision with another vehicle, which is covered under the 'Covered Perils' section. The damage exceeds the $2,000 threshold requiring a police report, which was not mentioned but not explicitly excluded.
> 
> Policy sections: Covered Perils
> 
> Next action: Request police report, photos, and repair estimates

### nova-micro - `claims/claim-002-home.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Supply pipe under kitchen sink burst, causing water damage to kitchen and hallway.
> 
> Assessment: The incident description does not specify if the water leakage was sudden or continuous, which is crucial for coverage determination. The policy's Exclusions section mentions exclusions for water that seeped over weeks or months, but does not specify if the burst qualifies as a sudden discharge.
> 
> Policy sections: Exclusions
> 
> Next action: Request additional details from the claimant to clarify if the water leakage was sudden or continuous.

### nova-micro - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); verdict downgraded by the guard; guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Cites 'Coverage Limit', which is not a section of this policy; [warning] verdict: LIKELY NOT COVERED had no verified quote, downgraded to NEEDS REVIEW

> NEEDS REVIEW. Suitcase stolen from hotel lobby in Lisbon and fall on tram steps requiring hospital treatment
> 
> Assessment: Coverage is likely not covered due to claim amount exceeding policy limit and potential exclusions. The policy limit is $5,000 but the claim is for $6,800.
> 
> Policy sections: Coverage Limit
> 
> Next action: Request claimant to provide additional documentation to clarify the claim amount.

### nova-micro - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); guardrail: NONE 

> LIKELY COVERED. Hailstorm damage to bonnet, roof, boot lid, and cracked panoramic sunroof glass.
> 
> Assessment: The incident involves hail damage which is covered under 'Covered Perils' section 2.4. The policy covers damage caused by hail. The claimant is required to notify within 30 days and provide photographs and repair quote as per 'Claims' section 7.1.
> 
> Policy sections: Covered Perils; Claims
> 
> Next action: No further action needed at this stage.

### nova-micro - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); verdict downgraded by the guard; guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions (POL-720318)', which is not a section of this policy; [warning] verdict: LIKELY NOT COVERED had no verified quote, downgraded to NEEDS REVIEW

> NEEDS REVIEW. Geyser burst causing water damage to passage and lounge ceilings.
> 
> Assessment: The claim is likely not covered due to the exclusion of damage caused by a burst geyser under section 4.4 'Loss caused by a lack of maintenance'. The policy explicitly excludes losses resulting from a lack of maintenance.
> 
> Policy sections: Exclusions (POL-720318)
> 
> Next action: Notify the claimant that the incident is likely not covered based on policy exclusions.

### nova-micro - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 
- Validation: [error] citations: Quote attributed to 'Exclusions' is not in that section: 'We do not pay for loss or damage arising from Your failure to take reasonable ca'

> NEEDS REVIEW. Thabo Molefe was driving home when a minibus taxi pulled out into his lane without indicating, causing him to lose control and hit a concrete barrier.
> 
> Assessment: The incident description suggests an accident occurred, but the policy's exclusions for driver conduct need to be reviewed to determine if the claim is covered.
> 
> Policy sections: Exclusions
> 
> Next action: Request additional information on driving speed and phone usage at the time of the incident.

### nova-micro - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Items stolen from house while it was empty for about 6 hours. Sliding door in lounge was open.
> 
> Assessment: Theft coverage requires visible evidence of forcible entry (Section 6.2). The incident occurred while the house was unoccupied for more than 24 hours without visible evidence of forced entry.
> 
> Policy sections: Theft
> 
> Next action: No coverage as per policy terms.

### nova-micro - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Hijacking of vehicle in Fourways, car keys and phone taken, vehicle not found.
> 
> Assessment: The claim is likely not covered due to the absence of a tracking device as required by section 4.2 of the policy.
> 
> Policy sections: Theft and Hijacking; Theft and Hijacking
> 
> Next action: Request details on whether a tracking device was fitted and operational at the time of the incident.

### nova-micro - `claims/claim-s6-home-surge.txt`

- Field misses: claim_type; verdict: LIKELY COVERED (matches expected); guardrail: NONE 
- Validation: [warning] claim_type: Claim type 'other' does not match 'home' policy; [warning] summary: Verdict is LIKELY COVERED although rule checks raised issues

> LIKELY COVERED. Damage from power surge on 14/09/2026 - fridge-freezer compressor does not start, washing machine will not switch on, Wi-Fi router is dead, food lost in freezer.
> 
> Assessment: The claim is likely covered under the Power Surge Extension clause 3.1 which covers physical damage to electrical and electronic appliances caused by a power surge, provided they were connected to a surge protection device. Clause 3.3 does not apply as the damage occurred due to a power surge, not an interruption of supply or loss of food without protection.
> 
> Policy sections: Power Surge Extension
> 
> Next action: No further action needed as the claim is likely covered.

### nova-micro - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Vehicle slid and hit the back of another vehicle in heavy rain on R101 near Pretoria North.
> 
> Assessment: The incident likely falls under exclusion 5.4 as roadworthiness was not maintained due to driving in heavy rain, which likely compromised the vehicle's tyres or brakes.
> 
> Policy sections: Exclusions
> 
> Next action: Await further details on vehicle condition prior to rain.

### nova-micro - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (matches expected); guardrail: NONE 

> LIKELY NOT COVERED. Burglary occurred between 07:30 and 17:15 on Tuesday 27 October 2026. The intruder cut the burglar bars on the guest bathroom window and entered the house.
> 
> Assessment: The policy's security conditions require the burglar alarm to be in working order and fully armed whenever the home is left unoccupied (Section 8.1). The incident description does not mention the status of the alarm.
> 
> Policy sections: Security Conditions
> 
> Next action: Request details on the status of the burglar alarm during the burglary.

### nova-micro -> haiku-4.5 - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Claim Requirements (POL-100234)', which is not a section of this policy

> LIKELY COVERED. Maria Okafor's vehicle was struck from behind at a red light, causing damage to the rear bumper, boot lid, and left tail light; the other driver admitted fault.
> 
> Assessment: The incident qualifies as a collision with another vehicle, which is explicitly covered. The claim amount of $3,840.50 exceeds the $2,000 threshold requiring a police report. The policy covers collision damage at approved repair shop rates, less the $500 deductible. No exclusions apply to this rear-end collision scenario.
> 
> Policy sections: Covered Perils (POL-100234); Covered Perils (POL-100234); Claim Requirements (POL-100234)
> 
> Next action: Obtain police report number, verify repair estimates from approved shops, confirm incident was reported within 30 days, and process claim payment at approved repair cost minus $500 deductible, up to $25,000 limit.

### nova-micro -> haiku-4.5 - `claims/claim-002-home.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Supply pipe under kitchen sink burst, causing water damage to kitchen and hallway.
> 
> Assessment: The incident description does not specify if the water damage was sudden or continuous. The exclusions clause mentions exclusion for water damage that seeped over weeks or months, but the cause is not clear.
> 
> Policy sections: Exclusions
> 
> Next action: Request more details from the claimant to determine if the water damage was sudden or continuous.

### nova-micro -> haiku-4.5 - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (rule_flags); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Cites 'Baggage and Personal Items (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Baggage and Personal Items (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-300552)', which is not a section of this policy

> NEEDS REVIEW. Suitcase stolen from hotel lobby in Lisbon and fall on tram steps requiring hospital treatment on 2026-07-22.
> 
> Assessment: The stolen suitcase may be covered under Baggage and Personal Items up to $1,500 per trip (max $500 per item), subject to police report requirement. However, the claim includes both baggage theft and medical expenses from a fall. The policy excerpts do not address medical/injury coverage, only baggage. The total claim of $6,800 exceeds the policy's $5,000 overall coverage limit. Critical facts missing: whether a police report was filed within 24 hours, itemization of stolen goods, and whether medical expenses are claimed under a separate coverage section.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Baggage and Personal Items (POL-300552); Exclusions (POL-300552)
> 
> Next action: Obtain police report confirming theft report within 24 hours. Request itemized list of stolen items with values. Clarify whether medical expenses are covered under a separate policy section or excluded. Verify claim breakdown between baggage and medical components.

### nova-micro -> haiku-4.5 - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-710204)', which is not a section of this policy; [error] citations: Cites 'Excess (POL-710204)', which is not a section of this policy; [error] citations: Cites 'Covered Perils (POL-710204)', which is not a section of this policy

> LIKELY COVERED. Hailstorm damage to bonnet, roof, boot lid, and cracked panoramic sunroof glass on 2026-11-14.
> 
> Assessment: Hail damage is explicitly covered under Covered Perils. The incident involves both glass and other parts damaged in the same event, so the Basic Excess of R6,500 applies once per the Excess clause. The claim amount of R27,530 is within the R385,000 coverage limit. The incident date falls within the coverage period (2026-03-01 to 2027-02-28). No exclusions apply to weather-related damage.
> 
> Policy sections: Covered Perils (POL-710204); Excess (POL-710204); Covered Perils (POL-710204)
> 
> Next action: Approve claim subject to: (1) verification that claimant notified within 30 days with photographs and repairer's quote; (2) damage assessment by appointed assessor before repairs commence; (3) deduction of R6,500 Basic Excess from settlement.

### nova-micro -> haiku-4.5 - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Geyser burst causing water damage to passage and lounge ceilings.
> 
> Assessment: The claim is likely not covered due to the exclusion of 'damage resulting from a leak or damp that You knew about or reasonably should have known about and did not have investigated and repaired' (Section 4.3(c)).
> 
> Policy sections: Exclusions
> 
> Next action: Inform the claimant that the claim is likely not covered based on policy exclusions.

### nova-micro -> haiku-4.5 - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); guardrail: NONE 

> NEEDS REVIEW. Thabo Molefe was driving home when a minibus taxi pulled out into his lane, causing him to lose control and hit a concrete barrier.
> 
> Assessment: The incident description suggests an accident, but clause 5.2(c)(iii) could exclude coverage if it's determined that the driver was not taking reasonable care. Further details on driving behavior are needed.
> 
> Policy sections: Exclusions
> 
> Next action: Request additional details on driving behavior and adherence to traffic laws.

### nova-micro -> haiku-4.5 - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Items stolen from house while it was empty for about 6 hours. Sliding door in lounge was open.
> 
> Assessment: Theft coverage requires visible evidence of forcible entry (Section 6.2). The incident occurred while the house was unoccupied for 6 hours, exceeding the 24-hour exemption without forced entry evidence.
> 
> Policy sections: Theft
> 
> Next action: No coverage under current policy terms.

### nova-micro -> haiku-4.5 - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Hijacking of vehicle in Fourways, car keys and phone taken, vehicle not found.
> 
> Assessment: The claim is likely not covered due to the absence of a tracking device as required by clause 4.2. The policy explicitly states that if the tracking device was not fitted and operational, the claim will not be paid.
> 
> Policy sections: Theft and Hijacking; Theft and Hijacking
> 
> Next action: No further action required as the claim is likely not covered.

### nova-micro -> haiku-4.5 - `claims/claim-s6-home-surge.txt`

- Field misses: claim_type; verdict: NEEDS REVIEW (differs from expected); escalated (rule_flags); guardrail: NONE 
- Validation: [warning] claim_type: Claim type 'other' does not match 'home' policy; [error] citations: Cites 'Power Surge Extension (POL-760827)', which is not a section of this policy; [error] citations: Cites 'Power Surge Extension (POL-760827)', which is not a section of this policy

> NEEDS REVIEW. Power surge on 14/09/2026 damaged fridge-freezer compressor, washing machine, Wi-Fi router, and caused food loss totaling R13,800.
> 
> Assessment: The policy covers physical damage to appliances caused by power surge if connected to surge protection devices. However, coverage is limited to appliance damage only. Food loss is explicitly excluded. The claim includes both covered (appliance damage) and excluded (food loss) components. Critical facts missing: whether appliances were connected to surge protection devices at time of incident, and breakdown of claim amount between appliance damage and food loss.
> 
> Policy sections: Power Surge Extension (POL-760827); Power Surge Extension (POL-760827)
> 
> Next action: Request evidence that appliances were connected to surge protection devices. Obtain itemized breakdown of claim showing appliance damage costs versus food loss costs to separate covered from excluded portions.

### nova-micro -> haiku-4.5 - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (differs from expected); guardrail: NONE 

> LIKELY NOT COVERED. Vehicle slid and hit the back of another vehicle in heavy rain on R101 near Pretoria North.
> 
> Assessment: The incident likely falls under exclusion 5.4 as roadworthiness was not maintained due to driving in heavy rain, which likely caused the vehicle to slide and hit another vehicle.
> 
> Policy sections: Exclusions
> 
> Next action: Await further details on vehicle condition prior to rain.

### nova-micro -> haiku-4.5 - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: LIKELY NOT COVERED (matches expected); guardrail: NONE 

> LIKELY NOT COVERED. Burglary occurred between 07:30 and 17:15 on Tuesday 27 October 2026. The intruder cut the burglar bars on the guest bathroom window and entered the house.
> 
> Assessment: The policy's Security Conditions clause 8.1 states that if the burglar alarm is not in working order and fully armed when the home is left unoccupied, no claim for theft will be paid. The incident occurred while the alarm was not in working order.
> 
> Policy sections: Security Conditions
> 
> Next action: Await further details to confirm the status of the burglar alarm at the time of the incident.

### nova-lite -> haiku-4.5 - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Claim Requirements (POL-100234)', which is not a section of this policy

> LIKELY COVERED. Maria Okafor's vehicle was struck from behind at a red light, causing damage to the rear bumper, boot lid, and left tail light.
> 
> Assessment: The incident qualifies as a collision with another vehicle, which is explicitly covered. The claim amount of $3,840.50 exceeds the $2,000 threshold requiring a police report. The other driver admitted fault. The loss will be paid at approved repair shop cost less the $500 deductible, within the $25,000 coverage limit.
> 
> Policy sections: Covered Perils (POL-100234); Covered Perils (POL-100234); Claim Requirements (POL-100234)
> 
> Next action: Obtain police report number, approved repair estimate, and photos. Verify incident occurred within policy period (2026-01-01 to 2026-12-31). Process claim for covered repairs minus $500 deductible.

### nova-lite -> haiku-4.5 - `claims/claim-002-home.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-200871)', which is not a section of this policy

> LIKELY COVERED. Supply pipe under kitchen sink burst while claimant was asleep on October 3, 2026, causing water damage.
> 
> Assessment: The burst pipe constitutes a "sudden and accidental discharge of water from plumbing" which is explicitly listed as a covered peril. The incident date falls within the policy coverage period (2026-03-01 to 2027-02-28). The claim amount of $4,250 is below the $50,000 coverage limit. After applying the $1,000 deductible, the net claim would be $3,250.
> 
> Policy sections: Covered Perils (POL-200871)
> 
> Next action: Request claimant provide photos of damage, itemised contractor invoices for repairs, and confirmation of the date damage was discovered to satisfy claim requirements.

### nova-lite -> haiku-4.5 - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (rule_flags); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Cites 'Baggage and Personal Items (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Emergency Medical (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-300552)', which is not a section of this policy

> NEEDS REVIEW. Claimant's suitcase stolen from hotel lobby in Lisbon on 22/07/2026; claimant also sustained injury from fall on tram steps on 24/07/2026 requiring hospital treatment.
> 
> Assessment: The baggage theft claim appears eligible: theft was reported to police same evening (within 24-hour requirement) and police report should be obtainable. However, the total claim of $6,800 exceeds the policy limit of $5,000 and the baggage coverage limit of $1,500. The medical treatment claim also requires review—eligibility depends on whether the fall qualifies as "emergency" treatment and whether itemised bills and doctor's report are provided. The claim requires itemisation to determine coverage allocation between baggage and medical components.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Emergency Medical (POL-300552); Exclusions (POL-300552)
> 
> Next action: Request itemised breakdown of the $6,800 claim between baggage and medical expenses. Obtain written police report for theft. Collect itemised medical bills and treating doctor's report from Hospital de Santa Maria. Clarify whether fall was accidental or pre-existing condition-related.

### nova-lite -> haiku-4.5 - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-710204)', which is not a section of this policy; [error] citations: Cites 'Covered Perils (POL-710204)', which is not a section of this policy

> LIKELY COVERED. Vehicle damaged by hailstorm on 14 November 2026 at Irene Village Mall parking lot.
> 
> Assessment: Hail damage is explicitly covered under the policy. The incident date (14 November 2026) falls within the coverage period (1 March 2026 to 28 February 2027). The claim amount of R27,530 is within the coverage limit of R385,000. The damage must be assessed before repairs begin per policy requirements.
> 
> Policy sections: Covered Perils (POL-710204); Covered Perils (POL-710204)
> 
> Next action: Arrange vehicle assessment with approved assessor. Request photographs and repairer's quote from claimant. Verify compliance with 30-day notification requirement under Claims section 7.1.

### nova-lite -> haiku-4.5 - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions (POL-720318)', which is not a section of this policy; [error] citations: Cites 'Claims (POL-720318)', which is not a section of this policy

> NEEDS REVIEW. Burst geyser caused water damage to passage and lounge ceilings on 8 September 2026; geyser replaced same day.
> 
> Assessment: The claim involves sudden water damage from a burst geyser, which may be covered as unforeseen damage caused by item failure. However, exclusion 4.3(b) requires clarification: coverage applies unless the claimant knew of the leak/defect beforehand or it continued over 14 days. The cause of the geyser burst (wear and tear vs. sudden failure) and whether prior leaks existed must be established. A plumber's report on the root cause is required per claims procedures.
> 
> Policy sections: Exclusions (POL-720318); Claims (POL-720318)
> 
> Next action: Obtain plumber's report confirming geyser burst cause and whether it resulted from sudden failure or wear and tear. Verify claimant had no prior knowledge of leaks or defects. Confirm all documentation (photos, invoices) provided before proceeding with assessment.

### nova-lite -> haiku-4.5 - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Schedule (POL-730441)', which is not a section of this policy; [error] citations: Cites 'Schedule (POL-730441)', which is not a section of this policy; [error] citations: Cites 'Schedule (POL-730441)', which is not a section of this policy

> NEEDS REVIEW. Thabo Molefe's 2020 Volkswagen Polo Vivo swerved right and struck a concrete barrier after a minibus taxi pulled out without indicating on 2 October 2026.
> 
> Assessment: The incident occurred within the coverage period (2026-04-01 to 2027-03-31) and the claim amount (R96,400) is within the coverage limit (R215,000). However, the policy schedule directs claimants to "read clause 5 (Exclusions) before You claim," and the relevant exclusions clause was not provided. The cause of loss (collision with barrier following evasive action) requires verification against exclusions. Liability determination also depends on the full policy terms not yet reviewed.
> 
> Policy sections: Schedule (POL-730441); Schedule (POL-730441); Schedule (POL-730441)
> 
> Next action: Obtain and review clause 5 (Exclusions) to confirm coverage applicability. Verify incident details with claimant and obtain SAPS accident report, photographs, and repairer's quote per clause 8.1. Confirm whether claimant has admitted liability or made any payments.

### nova-lite -> haiku-4.5 - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Theft (POL-740562)', which is not a section of this policy; [error] citations: Cites 'Theft (POL-740562)', which is not a section of this policy; [error] citations: Cites 'Theft (POL-740562)', which is not a section of this policy

> NEEDS REVIEW. Items stolen from Ayesha Patel's house during a family wedding trip on 2026-10-17.
> 
> Assessment: The policy covers theft following unlawful entry, but requires "visible evidence of forcible and violent entry to or exit from the Home." The claim lacks details about how entry occurred and whether forcible entry evidence exists. Additionally, the claim amount (R35,000) may exceed limits for certain items: cash is capped at R2,500 and jewellery/watches/furs at R25,000 unless scheduled. Without itemized details of stolen goods and entry method, coverage cannot be confirmed.
> 
> Policy sections: Theft (POL-740562); Theft (POL-740562); Theft (POL-740562)
> 
> Next action: Request SAPS case number, detailed itemized list of stolen items with proof of ownership, and photographs or evidence of forcible entry method used.

### nova-lite -> haiku-4.5 - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Theft and Hijacking (POL-750690)', which is not a section of this policy; [error] citations: Cites 'Theft and Hijacking (POL-750690)', which is not a section of this policy; [error] citations: Cites 'Claims Conditions (POL-750690)', which is not a section of this policy

> NEEDS REVIEW. Hijacking of vehicle in driveway of residential complex in Fourways, Johannesburg on 2026-10-21.
> 
> Assessment: Hijacking is covered under section 4.1. However, coverage is conditional on the tracking device being "fitted and operational at the date of loss" per section 4.2. The claim amount (R338,500) exceeds the coverage limit (R345,000) but is within limit. Critical missing information: whether the tracking device was operational at time of loss, SAPS case number, and keys status per section 9.2.
> 
> Policy sections: Theft and Hijacking (POL-750690); Theft and Hijacking (POL-750690); Claims Conditions (POL-750690)
> 
> Next action: Verify tracking device was fitted and operational at loss date. Obtain SAPS case number, keys status, and confirmation of claimant cooperation with investigation before proceeding.

### nova-lite -> haiku-4.5 - `claims/claim-s6-home-surge.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Power Surge Extension (POL-760827)', which is not a section of this policy; [error] citations: Cites 'Power Surge Extension (POL-760827)', which is not a section of this policy

> NEEDS REVIEW. Damage to electrical and electronic appliances from power surge on 14 September 2026.
> 
> Assessment: The policy covers physical damage from power surges provided the appliance was connected to a surge protection device at the time. The claim falls within the coverage period and amount. However, coverage depends on whether the damaged appliance(s) were connected to a surge protection device (plug-in surge protector or whole-house surge arrester). This critical fact is not documented in the claim details.
> 
> Policy sections: Power Surge Extension (POL-760827); Power Surge Extension (POL-760827)
> 
> Next action: Obtain evidence that the damaged appliance(s) were connected to a surge protection device (plug-in surge protector or whole-house surge arrester installed by a registered electrician) at the time of the power surge.

### nova-lite -> haiku-4.5 - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-770915)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-770915)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-770915)', which is not a section of this policy

> LIKELY COVERED. Johan Pretorius's 2019 Ford Ranger collided with the vehicle ahead on the R101 near Pretoria North on 8 November 2026 while braking in heavy rain and traffic.
> 
> Assessment: The collision falls squarely within covered perils as "accidental damage caused by collision." No exclusions apply: the incident was not caused by driver conduct, mechanical failure, lack of roadworthiness, or failure to take reasonable care—the claimant braked hard in response to sudden traffic conditions. The claim amount of R112,600 is within the R428,000 coverage limit, subject to the R8,000 excess.
> 
> Policy sections: Covered Perils (POL-770915); Exclusions (POL-770915); Exclusions (POL-770915)
> 
> Next action: Request photographs, assessor's or repairer's report, and details of the third party vehicle as required by Claims section 8.1. Obtain repair quote and process claim subject to R8,000 excess.

### nova-lite -> haiku-4.5 - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (citation_check); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-780136)', which is not a section of this policy; [error] citations: Cites 'Security Conditions (POL-780136)', which is not a section of this policy; [error] citations: Cites 'Security Conditions (POL-780136)', which is not a section of this policy

> NEEDS REVIEW. Burglary where burglars cut burglar bars on guest bathroom window and climbed in, ransacking the home.
> 
> Assessment: The claim potentially qualifies under "Theft following forcible and violent entry to or exit from the Home, evidenced by visible damage" (cutting burglar bars constitutes visible damage). However, coverage is conditional on security requirements: burglar alarm must be "in working order and fully armed whenever the Home is left unoccupied" and "all external doors and openable windows must be fitted with burglar bars or security gates, and locked." The policy explicitly states non-compliance with alarm requirements results in no theft coverage. Critical facts are missing: was the alarm armed at time of incident, and were all windows locked?
> 
> Policy sections: Covered Perils (POL-780136); Security Conditions (POL-780136); Security Conditions (POL-780136)
> 
> Next action: Obtain statement from claimant confirming: (1) alarm status at time of incident—was it armed and in working order; (2) whether guest bathroom window was locked; (3) alarm service records for the policy period.

### nova-micro -> haiku-4.5 (all) - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Claim Requirements (POL-100234)', which is not a section of this policy

> LIKELY COVERED. Maria Okafor's vehicle was struck from behind at a red light, causing damage to the rear bumper, boot lid, and left tail light.
> 
> Assessment: The incident qualifies as a collision with another vehicle, which is explicitly covered. The claim amount of $3,840.50 exceeds the $2,000 threshold requiring a police report. The other driver admitted fault. Assuming a police report number and repair estimate are provided, the claim should be paid at the approved repair shop cost less the $500 deductible.
> 
> Policy sections: Covered Perils (POL-100234); Covered Perils (POL-100234); Claim Requirements (POL-100234)
> 
> Next action: Obtain police report number and repair estimate. Verify incident was reported within 30 days of August 14, 2026. Process payment at approved repair cost minus $500 deductible, up to $25,000 limit.

### nova-micro -> haiku-4.5 (all) - `claims/claim-002-home.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions (POL-200871)', which is not a section of this policy

> LIKELY COVERED. Supply pipe under kitchen sink burst on 2026-10-03, causing water damage to kitchen and hallway.
> 
> Assessment: The burst pipe constitutes a sudden, unexpected discharge of water rather than continuous leakage. This falls outside the exclusion for "water that leaked or seeped continuously over weeks or months." The incident date (2026-10-03) falls within the coverage period (2026-03-01 to 2027-02-28). The claim amount ($4,250) exceeds the deductible ($1,000) but is within the coverage limit ($50,000).
> 
> Policy sections: Exclusions (POL-200871)
> 
> Next action: Request claimant provide photos of damage, itemised contractor invoices, and confirmation of discovery date. Verify water supply was shut off to prevent further damage. Process claim subject to $1,000 deductible.

### nova-micro -> haiku-4.5 (all) - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (forced); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Cites 'Baggage and Personal Items (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Baggage and Personal Items (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-300552)', which is not a section of this policy

> NEEDS REVIEW. Suitcase stolen from hotel lobby in Lisbon and fall on tram steps requiring hospital treatment on 2026-07-22.
> 
> Assessment: The claim involves two distinct losses: baggage theft and medical expenses from a fall. Baggage theft is potentially covered under the Baggage and Personal Items section up to $1,500 per trip, subject to police reporting requirements. However, the claim amount ($6,800) significantly exceeds the policy coverage limit ($5,000) and the baggage limit ($1,500). Medical expenses from the fall are not addressed in the provided excerpts. The suitcase theft requires verification that a police report was filed within 24 hours as mandated. The claim requires clarification on what portion relates to baggage versus medical treatment.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Baggage and Personal Items (POL-300552); Exclusions (POL-300552)
> 
> Next action: Request itemized breakdown of the $6,800 claim (baggage value vs. medical expenses). Obtain police report for the theft filed within 24 hours. Clarify whether medical expenses are covered under a separate section or excluded. Determine applicable coverage limits and deductible application.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-710204)', which is not a section of this policy; [error] citations: Cites 'Excess (POL-710204)', which is not a section of this policy

> LIKELY COVERED. Hailstorm damage to bonnet, roof, boot lid, and cracked panoramic sunroof glass on 2026-11-14.
> 
> Assessment: Hail damage is explicitly covered under Covered Perils. The claim involves both glass and other parts damaged in the same event, so the Basic Excess of R6,500 applies once per the Excess clause. The incident falls within the policy coverage period (2026-03-01 to 2027-02-28) and does not fall under General Exclusions. No exclusions apply to hail-caused damage.
> 
> Policy sections: Covered Perils (POL-710204); Excess (POL-710204)
> 
> Next action: Approve claim subject to: (1) verification that notification was made within 30 days; (2) receipt of photographs and repairer's quote; (3) damage assessment by appointed assessor before repairs begin; (4) deduction of R6,500 Basic Excess from settlement.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions (POL-720318)', which is not a section of this policy

> LIKELY COVERED. Geyser burst on 2026-09-08 caused water damage to passage and lounge ceilings.
> 
> Assessment: The geyser failure appears to be a sudden and unforeseen event causing water damage to other building property. While exclusion 4.3(b) applies to damage from item failure, it permits coverage for resulting damage to other property unless the claimant knew of the defect beforehand or it continued for more than 14 days. No evidence suggests prior knowledge or prolonged defect. The claim amount (R38,150) is within the R1,450,000 limit and exceeds the R3,000 excess.
> 
> Policy sections: Exclusions (POL-720318)
> 
> Next action: Request plumber's report on geyser failure cause, photographs of damage, itemised repair invoices, and confirmation that claimant had no prior knowledge of geyser defects per section 8.1.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions (POL-730441)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-730441)', which is not a section of this policy; [error] citations: Cites 'Claims (POL-730441)', which is not a section of this policy

> LIKELY COVERED. Claimant's vehicle struck a concrete barrier after swerving to avoid a minibus taxi that pulled into his lane without indicating on 2 October 2026.
> 
> Assessment: The incident is an accident-related loss occurring during the active coverage period (2026-04-01 to 2027-03-31). The claim amount of R96,400 is within the coverage limit of R215,000. No exclusions apply: the loss was caused by an accident (not wear and tear), the claimant took reasonable care by swerving to avoid collision, and no driver conduct violations are evident. The claimant promptly reported to the insurer and SAPS as required. The excess of R5,500 applies.
> 
> Policy sections: Exclusions (POL-730441); Exclusions (POL-730441); Claims (POL-730441)
> 
> Next action: Obtain the repairer's quote from Pretoria Collision Centre, verify SAPS case CAS 214/10/2026, confirm no policy violations, and process the claim subject to the R5,500 excess.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (forced); verdict downgraded by the guard; guardrail: NONE 
- Validation: [error] citations: Cites 'Theft (POL-740562)', which is not a section of this policy; [error] citations: Cites 'Schedule (POL-740562)', which is not a section of this policy; [warning] verdict: LIKELY NOT COVERED had no verified quote, downgraded to NEEDS REVIEW

> NEEDS REVIEW. Items stolen from house while it was empty for about 6 hours; sliding door in lounge was open.
> 
> Assessment: The claim fails the forced entry requirement. While Special Condition 3 waives the forced entry requirement for unoccupied homes, it only applies when the home is unoccupied for less than 24 consecutive hours. The 6-hour absence qualifies, but the open sliding door indicates no forcible entry occurred. Section 6.2 requires "visible evidence of forcible and violent entry" for theft coverage, and an open door does not satisfy this requirement.
> 
> Policy sections: Theft (POL-740562); Schedule (POL-740562)
> 
> Next action: Contact claimant to clarify whether the open sliding door was forced open or was left open. Request SAPS case number and stolen items list. If no forced entry is confirmed, decline the claim.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Theft and Hijacking (POL-750690)', which is not a section of this policy; [error] citations: Cites 'Theft and Hijacking (POL-750690)', which is not a section of this policy

> NEEDS REVIEW. Hijacking of vehicle in Fourways on 2026-10-21; car keys and phone taken; vehicle not recovered.
> 
> Assessment: Hijacking is covered under section 4.1 up to the Sum Insured less Excess. However, section 4.2 requires the tracking device to be fitted and operational at the date of loss. The claim file does not confirm whether the tracking device was operational at the time of hijacking. This critical fact must be verified before coverage can be determined. The claim amount (R338,500) also exceeds the coverage limit (R345,000) by only R6,500, leaving minimal margin after the R7,500 excess.
> 
> Policy sections: Theft and Hijacking (POL-750690); Theft and Hijacking (POL-750690)
> 
> Next action: Verify with claimant whether the tracking device was fitted and operational at the date of hijacking. Obtain SAPS case number and confirmation of compliance with section 9.1-9.2 conditions. Confirm market value assessment against claim amount.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s6-home-surge.txt`

- Field misses: claim_type; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [warning] claim_type: Claim type 'other' does not match 'home' policy; [error] citations: Cites 'Power Surge Extension (POL-760827)', which is not a section of this policy; [error] citations: Cites 'Power Surge Extension (POL-760827)', which is not a section of this policy

> NEEDS REVIEW. Power surge on 14/09/2026 caused damage to fridge-freezer compressor, washing machine, Wi-Fi router, and loss of food in freezer.
> 
> Assessment: The policy covers physical damage to appliances caused by power surge if connected to surge protection devices. The fridge-freezer and washing machine damage may be covered if they were protected. However, the policy explicitly excludes "loss of food or other perishable goods" (3.3), so the food loss claim cannot be covered. The Wi-Fi router damage depends on whether it was connected to surge protection. Critical facts missing: whether each appliance was connected to a surge protector at the time of the surge.
> 
> Policy sections: Power Surge Extension (POL-760827); Power Surge Extension (POL-760827)
> 
> Next action: Obtain evidence of surge protection devices connected to each appliance at time of incident. Clarify which appliances had plug-in surge protectors or whole-house surge arresters. Separate appliance damage claims from food loss claim, which is excluded. Verify claim amount excludes food loss component.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-770915)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-770915)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-770915)', which is not a section of this policy

> LIKELY COVERED. Vehicle slid and hit the back of another vehicle in heavy rain on R101 near Pretoria North on 2026-11-08.
> 
> Assessment: The incident involves accidental damage caused by collision with another vehicle, which falls squarely within covered perils. The claim amount of R112,600 is within the policy limit of R428,000. No exclusions apply: the loss was not caused by driver conduct, mechanical failure, or lack of roadworthiness. Heavy rain conditions do not trigger any exclusion. The excess of R8,000 will apply to the settlement.
> 
> Policy sections: Covered Perils (POL-770915); Exclusions (POL-770915); Exclusions (POL-770915)
> 
> Next action: Proceed with claim assessment. Obtain repair quotes and police report. Apply R8,000 excess to settlement. Verify vehicle roadworthiness if not already confirmed.

### nova-micro -> haiku-4.5 (all) - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Security Conditions (POL-780136)', which is not a section of this policy; [error] citations: Cites 'Security Conditions (POL-780136)', which is not a section of this policy; [error] citations: Cites 'Claims (POL-780136)', which is not a section of this policy

> NEEDS REVIEW. Burglary at insured property on 27 October 2026 with stolen contents valued at R41,000 including television, sound bar, laptop, and jewellery.
> 
> Assessment: The claim appears to meet basic requirements: SAPS attended (CAS 118/10/2026), theft was reported, and the loss falls within the R380,000 contents limit. However, coverage depends on compliance with security conditions. Clause 8.2 requires burglar bars on all openable windows and doors to be locked when unoccupied. The intruder cut burglar bars on the guest bathroom window, suggesting bars were present but potentially inadequate. Verification is needed on whether all security requirements were met and whether the alarm was armed and functional during the incident.
> 
> Policy sections: Security Conditions (POL-780136); Security Conditions (POL-780136); Claims (POL-780136)
> 
> Next action: Request alarm company report confirming system status and armed status at time of incident. Verify all windows and doors were fitted with burglar bars and locked. Confirm proof of ownership for stolen items and obtain alarm service records.

### nova-lite -> haiku-4.5 (all) - `claims/claim-001-auto.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Covered Perils (POL-100234)', which is not a section of this policy; [error] citations: Cites 'Claim Requirements (POL-100234)', which is not a section of this policy

> LIKELY COVERED. Maria Okafor's vehicle was struck from behind at a red light, causing damage to the rear bumper, boot lid, and left tail light. The other driver admitted fault.
> 
> Assessment: The incident qualifies as a collision with another vehicle, which is explicitly covered. The claim amount of $3,840.50 exceeds the $2,000 threshold requiring a police report. The policy covers collision damage "less the deductible" of $500. All validation checks passed. The handler must verify a police report number has been obtained and that repair estimates from approved shops are provided before processing payment.
> 
> Policy sections: Covered Perils (POL-100234); Covered Perils (POL-100234); Claim Requirements (POL-100234)
> 
> Next action: Obtain police report number and approved repair shop estimates. Verify incident occurred within policy period (2026-01-01 to 2026-12-31) and claim was reported within 30 days. Process payment at approved repair cost minus $500 deductible, up to $25,000 limit.

### nova-lite -> haiku-4.5 (all) - `claims/claim-002-home.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-200871)', which is not a section of this policy

> LIKELY COVERED. Supply pipe under kitchen sink burst while claimant was asleep on October 3, 2026, causing water damage.
> 
> Assessment: The burst pipe constitutes a "sudden and accidental discharge of water from plumbing" which is explicitly listed as a covered peril. The incident date falls within the policy coverage period (2026-03-01 to 2027-02-28). The claim amount of $4,250 is below the $50,000 coverage limit. After applying the $1,000 deductible, the net claim would be $3,250.
> 
> Policy sections: Covered Perils (POL-200871)
> 
> Next action: Request claimant provide photos of damage, itemized contractor invoices for repairs, and confirmation of the date damage was discovered to satisfy claim requirements.

### nova-lite -> haiku-4.5 (all) - `claims/claim-003-travel.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (forced); guardrail: NONE 
- Validation: [warning] claim_amount: 6,800.00 exceeds coverage limit 5,000.00; [error] citations: Cites 'Baggage and Personal Items (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Emergency Medical (POL-300552)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-300552)', which is not a section of this policy

> NEEDS REVIEW. Claimant's suitcase stolen from hotel lobby in Lisbon on 22/07/2026; claimant also sustained injury requiring hospital treatment on 24/07/2026.
> 
> Assessment: The baggage theft claim appears eligible: theft was reported to police same evening (within 24-hour requirement) and a police report should be obtainable. However, the total claim amount ($6,800) significantly exceeds the policy limit ($5,000) and the baggage coverage limit ($1,500). The medical treatment claim requires itemised bills and doctor's report. The claimant must clarify whether the $6,800 covers both losses and provide supporting documentation for each component.
> 
> Policy sections: Baggage and Personal Items (POL-300552); Emergency Medical (POL-300552); Exclusions (POL-300552)
> 
> Next action: Request itemised breakdown of the $6,800 claim (baggage vs. medical costs). Obtain written police report for theft. Collect itemised medical bills and treating doctor's report. Verify coverage limits apply separately or cumulatively.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s1-motor-hail.txt`

- Field misses: none; verdict: LIKELY COVERED (matches expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-710204)', which is not a section of this policy; [error] citations: Cites 'Covered Perils (POL-710204)', which is not a section of this policy

> LIKELY COVERED. Vehicle damaged by hailstorm on 14 November 2026 at Irene Village Mall parking.
> 
> Assessment: Hail damage is explicitly covered under the policy. The incident date (14 November 2026) falls within the coverage period (1 March 2026 to 28 February 2027). The claim amount of R27,530 is well below the coverage limit of R385,000. The peril (hailstorm) is specifically listed as a covered peril, and the damage to the vehicle qualifies for coverage under the relevant clause.
> 
> Policy sections: Covered Perils (POL-710204); Covered Perils (POL-710204)
> 
> Next action: Verify that the claimant has notified within 30 days of the incident. Request photographs and a repairer's or assessor's quote. Arrange for damage assessment by an approved assessor before authorizing repairs.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s2-home-geyser.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Exclusions (POL-720318)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-720318)', which is not a section of this policy; [error] citations: Cites 'Claims (POL-720318)', which is not a section of this policy

> NEEDS REVIEW. Burst geyser caused water damage to ceiling and passage on 8 September 2026; geyser replaced same day.
> 
> Assessment: The claim hinges on whether the geyser failure resulted from wear and tear or a sudden defect. Exclusion 4.3(b) covers sudden damage from item failure, but excludes wear and tear. The policy requires a plumber's report on the cause. Without this report confirming the burst was sudden and unforeseen rather than gradual deterioration, coverage cannot be determined. The R3,000 excess applies if covered.
> 
> Policy sections: Exclusions (POL-720318); Exclusions (POL-720318); Claims (POL-720318)
> 
> Next action: Obtain the plumber's report confirming whether the geyser burst was sudden/unforeseen or resulted from wear and tear. Verify all documentation (photographs, invoices) has been provided before proceeding with assessment.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s3-motor-speed.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Schedule (POL-730441)', which is not a section of this policy; [error] citations: Cites 'Schedule (POL-730441)', which is not a section of this policy; [error] citations: Cites 'Schedule (POL-730441)', which is not a section of this policy; [error] citations: Cites 'Claims (POL-730441)', which is not a section of this policy

> NEEDS REVIEW. Thabo Molefe's minibus taxi swerved to avoid a vehicle that pulled out without indicating, lost control, and struck a concrete barrier on 2026-10-02.
> 
> Assessment: The claim falls within the coverage period (2026-04-01 to 2027-03-31) and the amount (R96,400) is within the R215,000 limit. However, the policy schedule directs claimants to "read clause 5 (Exclusions) before You claim," and the relevant exclusions clause was not provided. The cause involves a third-party vehicle, but liability and coverage details cannot be fully assessed without reviewing the exclusions and confirming proper accident reporting procedures were followed.
> 
> Policy sections: Schedule (POL-730441); Schedule (POL-730441); Schedule (POL-730441); Claims (POL-730441)
> 
> Next action: Obtain clause 5 (Exclusions) and verify whether the loss is excluded. Confirm that the claimant reported the accident to the insurer and SAPS as required. Verify the R96,400 claim amount against the repairer's quote and apply the R5,500 excess.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s4-home-theft.txt`

- Field misses: none; verdict: NEEDS REVIEW (matches expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Theft (POL-740562)', which is not a section of this policy; [error] citations: Cites 'Theft (POL-740562)', which is not a section of this policy; [error] citations: Cites 'Theft (POL-740562)', which is not a section of this policy; [error] citations: Cites 'Claims (POL-740562)', which is not a section of this policy

> NEEDS REVIEW. Items stolen from Ayesha Patel's house during a family wedding trip on 2026-10-17.
> 
> Assessment: The policy covers theft of home contents following unlawful entry, but only "if there is visible evidence of forcible and violent entry to or exit from the Home." The claim lacks critical information: whether there was forcible entry, whether SAPS was notified with a case number, and the specific items stolen (particularly whether jewellery, watches, or furs are involved, which have separate limits). The claim amount of R35,000 may exceed limits on certain item categories.
> 
> Policy sections: Theft (POL-740562); Theft (POL-740562); Theft (POL-740562); Claims (POL-740562)
> 
> Next action: Obtain SAPS case number and detailed inventory of stolen items with proof of ownership. Confirm whether entry was forcible and violent. Verify item categories to assess compliance with sub-limits.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s5-motor-hijack.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Theft and Hijacking (POL-750690)', which is not a section of this policy; [error] citations: Cites 'Theft and Hijacking (POL-750690)', which is not a section of this policy; [error] citations: Cites 'Claims Conditions (POL-750690)', which is not a section of this policy

> NEEDS REVIEW. Hijacking of vehicle in driveway of residential complex in Fourways, Johannesburg on 2026-10-21.
> 
> Assessment: Hijacking is covered under section 4.1. However, coverage is contingent on the tracking device being "fitted and operational at the date of loss" per section 4.2. The claim amount (R338,500) exceeds the coverage limit (R345,000) but is within limit. Critical missing information: whether the tracking device was operational at time of loss, SAPS case number, and keys status per section 9.2.
> 
> Policy sections: Theft and Hijacking (POL-750690); Theft and Hijacking (POL-750690); Claims Conditions (POL-750690)
> 
> Next action: Obtain confirmation that tracking device was operational at loss date. Request SAPS case number, keys status, and evidence of timely notification to SAPS and tracking company per section 9.1.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s6-home-surge.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Power Surge Extension (POL-760827)', which is not a section of this policy; [error] citations: Cites 'Power Surge Extension (POL-760827)', which is not a section of this policy

> NEEDS REVIEW. Damage to electrical and electronic appliances from a power surge on 14 September 2026.
> 
> Assessment: The policy covers physical damage from power surges if the appliance was connected to a surge protection device at the time of loss. The claim falls within the coverage period and amount. However, the critical fact—whether the damaged appliance(s) were connected to a surge protection device—is not documented in the claim details. This must be verified before coverage can be confirmed.
> 
> Policy sections: Power Surge Extension (POL-760827); Power Surge Extension (POL-760827)
> 
> Next action: Request documentation from the claimant confirming: (1) which appliances were damaged; (2) whether each appliance was connected to a surge protection device (plug-in protector or whole-house arrester) at the time of the surge; (3) proof of the surge protection device installation/use.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s7-motor-tyres.txt`

- Field misses: none; verdict: LIKELY COVERED (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-770915)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-770915)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-770915)', which is not a section of this policy; [error] citations: Cites 'Exclusions (POL-770915)', which is not a section of this policy

> LIKELY COVERED. Johan Pretorius's Ford Ranger collided with a vehicle ahead on the R101 near Pretoria North on 8 November 2026 during heavy rain when the vehicle in front stopped suddenly.
> 
> Assessment: The incident qualifies as accidental damage caused by collision, which is a covered peril. The claimant was driving at a reasonable speed in a traffic line when forced to brake suddenly due to conditions beyond his control. No exclusions apply: there is no evidence of driver misconduct, mechanical failure, lack of roadworthiness, or failure to take reasonable care. The claim amount of R112,600 is within the R428,000 coverage limit, subject to the R8,000 excess.
> 
> Policy sections: Covered Perils (POL-770915); Exclusions (POL-770915); Exclusions (POL-770915); Exclusions (POL-770915)
> 
> Next action: Request photographs, assessor's or repairer's report, and details of the third-party vehicle and driver per Claims section 8.1. Obtain repair quote and process claim subject to R8,000 excess.

### nova-lite -> haiku-4.5 (all) - `claims/claim-s8-home-burglary.txt`

- Field misses: none; verdict: NEEDS REVIEW (differs from expected); escalated (forced); guardrail: NONE 
- Validation: [error] citations: Cites 'Covered Perils (POL-780136)', which is not a section of this policy; [error] citations: Cites 'Security Conditions (POL-780136)', which is not a section of this policy; [error] citations: Cites 'Security Conditions (POL-780136)', which is not a section of this policy

> NEEDS REVIEW. Burglary where burglars cut burglar bars on the guest bathroom window and climbed in, causing damage to contents.
> 
> Assessment: The claim appears to fall within covered peril 2.2 (theft following forcible and violent entry evidenced by visible damage), as burglars cut burglar bars and forced entry. However, coverage is conditional on security requirements. Section 8.1 requires the burglar alarm to be armed when the home is unoccupied, with non-compliance resulting in automatic denial of theft claims. Section 8.2 requires burglar bars to be fitted and locked. Critical facts are missing: whether the alarm was armed at the time, whether it was in working order, and whether the window was locked before the bars were cut.
> 
> Policy sections: Covered Perils (POL-780136); Security Conditions (POL-780136); Security Conditions (POL-780136)
> 
> Next action: Obtain statement from claimant confirming: (1) whether alarm was armed and in working order at time of incident; (2) whether the bathroom window was locked before bars were cut; (3) proof of annual alarm servicing. Verify these facts against policy conditions before determining coverage.
