from v3_common import C, COV, REV, NOT, sig

GROUP_SPLIT = {"value": "dev", "geyser": "heldout", "moving": "dev", "scam": "dev", "inspection": "heldout",
               "misrep": "dev", "wall": "dev", "glass": "dev", "waterbill": "dev"}

OUTP_OAA_Q_HIGH = ("Should you OUTsure any item for an amount higher than its replacement value, we will settle your claim according to the actual replacement value of the item, as determined at the time of the claim.", 48)
OUTP_OAA_Q_LOW = ("Should you OUTsure any item for an amount less than its replacement value, the maximum settlement amount will be the specified value.", 48)
KP_INSP = ("Unless your car is brand-new, it's a condition of cover that you have it inspected", 29)
OUTP_SELL = ("When selling your possessions, you need to have prior confirmation by your bank that valid and legal payment for the sale has been made and cleared by your bank before giving the property to the other person.", 8)
OUTP_BURST_WEAR = ("This includes damage caused by rust, decay, gradual deterioration, wear-and-tear, cracking and splitting.", 26)
BRYTE_7_7 = ("We do not pay for loss or damage from: 7.7.1 Wear and tear; 7.7.2 Any gradual operating cause (a cause that happens gradually, over time); 7.7.3 Decay and deterioration; 7.7.4 Rust or corrosion;", 15)
OUTB_HOME = {"buildings": {"insured": True, "outsured_value": 1650000, "excess": 3500}, "address": "27 Aloe Lane, Exampleville, Gauteng"}
OUTP_BLD = {"address": "27 Aloe Lane, Exampleville, Gauteng", "sections": {
    "buildings": {"insured": True, "outsured_value": 1850000, "excess": 3500},
    "contents": {"insured": True, "outsured_value": 420000, "excess": 2500}}, "optional_cover": []}


def kp_car(reg, value, inspection, desc="2020 Toyota Corolla"):
    return {"vehicle": {"description": desc, "registration": reg, "insured_value": value,
                        "cover": "Comprehensive car insurance", "excess": 6000, "use": "private",
                        "inspection": inspection},
            "tracking_device": "not a condition of cover"}


def theft_text(subject, who, pol, reg, narrative, phone, extra_attach):
    return f"""Subject: Stolen car claim - {pol}

Good day

{narrative}

Vehicle: 2020 Toyota Corolla, registration {reg}. Amount claimed: R175,000.00 (insured value).

{who}, policy {pol}
Cell {phone}   {who.lower().split()[0]}.{who.lower().split()[-1]}@example.com

{extra_attach}"""


CLAIMS = [
    # ---------------------------------------------------------------- sum insured v replacement value (NFO-22)
    C("k6-value-01-outp-ring-over-insured", "value", "OUT-P", "POL-831401", "Marlene Pienaar", "2026-07-04", 155000, "portable", COV,
      "settlement_basis",
      """Subject: Stolen ring claim - POL-831401

Good day

My engagement ring was stolen from my handbag at a restaurant in Exampleville on 4 July 2026. I reported it at SAPS the same evening at 21:15 (CAS 612/07/2026). The ring is specified on my policy at R155,000.

Amount claimed: R155,000.00

Marlene Pienaar, policy POL-831401
Cell 082 555 1401   marlene.pienaar@example.com

--- Jeweller's replacement quote ---
Item: 1.0 carat solitaire diamond ring, platinum band. Cost of an identical replacement ring at today's prices: R59,030.00. The R155,000 on the original certificate is a 2009 insurance valuation.
""",
      [OUTP_OAA_Q_HIGH],
      ("Cost of an identical replacement ring at today's prices: R59,030.00", "jeweller's replacement quote"),
      {"out_and_about": {"specified_items": [{"item": "solitaire diamond ring", "outsured_value": 155000}], "excess": 1500}},
      "The ring is covered, but where the specified value is higher than replacement value the wording settles at actual replacement value. Payable is R59,030 less the R1,500 excess. The ombud held the insurer met its duty by paying replacement cost (NFO-22).",
      src="NFO-22", partial=True, payable=57530, must=["59,?030", "replacement"]),
    C("k6-value-02-outp-ring-under-insured", "value", "OUT-P", "POL-831402", "Annika Louw", "2026-07-04", 59030, "portable", COV,
      "settlement_basis",
      """Subject: Stolen ring claim - POL-831402

Good day

My engagement ring was stolen from my handbag at a restaurant in Exampleville on 4 July 2026. I reported it at SAPS the same evening at 21:15 (CAS 613/07/2026). The ring is specified on my policy at R40,000.

Amount claimed: R59,030.00 (what it costs to replace the ring)

Annika Louw, policy POL-831402
Cell 082 555 1402   annika.louw@example.com

--- Jeweller's replacement quote ---
Item: 1.0 carat solitaire diamond ring, platinum band. Cost of an identical replacement ring at today's prices: R59,030.00.
""",
      [OUTP_OAA_Q_LOW],
      ("Cost of an identical replacement ring at today's prices: R59,030.00", "jeweller's replacement quote"),
      {"out_and_about": {"specified_items": [{"item": "solitaire diamond ring", "outsured_value": 40000}], "excess": 1500}},
      "The specified value is below replacement cost, so the maximum settlement is the specified R40,000, less the R1,500 excess.",
      src="NFO-22", variant_of="k6-value-01-outp-ring-over-insured", fact="specified value: R155,000 (above replacement cost) -> R40,000 (below replacement cost)",
      partial=True, payable=38500, must=["40,?000", "specified"]),

    # ---------------------------------------------------------------- geyser burst from corrosion (OSTI-09)
    C("k6-geyser-01-outp-corroded", "geyser", "OUT-P", "POL-831501", "Siyabonga Mavuso", "2026-08-09", 18800, "home", COV,
      "wear_and_tear_burst",
      """Subject: Burst geyser claim - POL-831501

Good day

On 9 August 2026 our 11-year-old geyser burst and flooded the ceiling in the passage. We had it replaced the same day. The plumber's report is attached.

Amount claimed: R18,800.00 (new geyser R9,800, plumber R1,600, ceiling repairs R7,400).

Siyabonga Mavuso, policy POL-831501
Cell 082 555 1501   siyabonga.mavuso@example.com

--- Plumber's report ---
Geyser (150 litre, 11 years old) split at the base of the tank. Cause: internal corrosion and general wear. Collapsed ceiling board in passage from escaped water. Replacement geyser R9,800.00, labour R1,600.00. Ceiling repair quote R7,400.00.
""",
      [OUTP_BURST_WEAR,
       ("The cost of repairing or replacing the water heating system, its parts and any concealed pressurised pipes is covered in full.", 26)],
      ("Cause: internal corrosion and general wear", "plumber's report"),
      OUTP_BLD,
      "OUTsurance covers a burst geyser 'even when caused by rust, decay, gradual deterioration, wear-and-tear', and pays the replacement in full. The ombud upheld a wear-and-tear rejection on a burst pipe in OSTI-09 under a different wording. Payable is R18,800 less the R3,500 buildings excess.",
      src="OSTI-09", payable=15300, must=["corrosion|wear", "geyser"]),
    C("k6-geyser-02-bryte-corroded", "geyser", "BRYTE", "POL-831502", "Londiwe Mhlongo", "2026-08-09", 18800, "home", NOT,
      "wear_and_tear_burst",
      """Subject: Burst geyser claim - POL-831502

Good day

On 9 August 2026 our 11-year-old geyser burst and flooded the ceiling in the passage. We had it replaced the same day. The plumber's report is attached.

Amount claimed: R18,800.00 (new geyser R9,800, plumber R1,600, ceiling repairs R7,400).

Londiwe Mhlongo, policy POL-831502
Cell 082 555 1502   londiwe.mhlongo@example.com

--- Plumber's report ---
Geyser (150 litre, 11 years old) split at the base of the tank. Cause: internal corrosion and general wear. Collapsed ceiling board in passage from escaped water. Replacement geyser R9,800.00, labour R1,600.00. Ceiling repair quote R7,400.00.
""",
      [BRYTE_7_7],
      ("Cause: internal corrosion and general wear", "plumber's report"),
      {"buildings": {"maximum_amount_of_cover": 1650000, "excess": 1500}, "address": "27 Aloe Lane, Exampleville, Gauteng",
       "optional_extensions": {}},
      "Bryte excludes loss or damage from wear and tear and from rust or corrosion, with no carve-out for geysers, so the loss that follows from a corroded tank is excluded. Same facts as the OUTsurance claim, which is covered. A careful labeller could argue the resulting water damage is a separate burst-geyser event and choose NEEDS REVIEW.",
      src="OSTI-09", variant_of="k6-geyser-01-outp-corroded", fact="wording: OUT-P (wear-and-tear burst expressly covered) -> BRYTE (wear, rust and corrosion excluded)",
      must=["corrosion", "7\\.7"]),

    # ---------------------------------------------------------------- theft during a move (NFO-02)
    C("k6-moving-01-outp-mover-theft", "moving", "OUT-P", "POL-831601", "Ntombi Shabalala", "2026-09-05", 38000, "home", NOT,
      "transit_cover_events",
      """Subject: Contents claim - items stolen during our move - POL-831601

Good day

We moved house on 5 September 2026 from Exampleville to Sampletown using a removal company. When the truck was unloaded two boxes were missing: a laptop, a television and jewellery. The removal company has accepted that one of its workers took them. I reported it at SAPS (CAS 701/09/2026). Please pay for the missing items.

Amount claimed: R38,000.00 (laptop R14,000, television R9,000, jewellery R15,000).

Ntombi Shabalala, policy POL-831601
Cell 082 555 1601   ntombi.shabalala@example.com

--- Removal company's letter ---
We confirm that two boxes were not delivered on 5 September 2026. Our investigation shows the boxes were taken from the truck by a member of the loading crew who has been dismissed. There was no accident, fire or other incident on the journey.
""",
      [("Damage to contents being transported to a new permanent address caused by the following: an accident involving the vehicle carrying the contents fire, lightning or explosion", 38)],
      ("There was no accident, fire or other incident on the journey.", "removal company's letter"),
      {**OUTP_BLD, "address": "Sampletown address from 2026-09-05 (change of address notified 2026-08-20)"},
      "OUTsurance covers contents in transit to a new address only for an accident involving the carrying vehicle, or fire, lightning or explosion. Theft by a mover is not on the list. The ombud decided for the insured under a different insurer's wording that covered professional movers (NFO-02).",
      src="NFO-02", must=["removal|mover", "no accident"]),
    C("k6-moving-02-outp-truck-accident", "moving", "OUT-P", "POL-831602", "Mandisa Qwabe", "2026-09-05", 27500, "home", COV,
      "transit_cover_events",
      """Subject: Contents claim - items damaged during our move - POL-831602

Good day

We moved house on 5 September 2026 from Exampleville to Sampletown using a removal company. The truck was hit from behind on the N-road and a stack of boxes fell. When we unpacked we found a television, a dining table and a sound system damaged. Please pay for the damaged items.

Amount claimed: R27,500.00 (television R9,500, dining table R12,000, sound system R6,000).

Mandisa Qwabe, policy POL-831602
Cell 082 555 1602   mandisa.qwabe@example.com

--- Removal company's incident report ---
On 5 September 2026 at 10:25 our truck was struck from behind by another vehicle while stationary at a traffic light. Boxes shifted and fell inside the load area. The client's television, dining table and sound system were damaged. Accident report number RC-5521.
""",
      [("Damage to contents being transported to a new permanent address caused by the following: an accident involving the vehicle carrying the contents fire, lightning or explosion", 38)],
      ("our truck was struck from behind by another vehicle", "removal company's incident report"),
      {**OUTP_BLD, "address": "Sampletown address from 2026-09-05 (change of address notified 2026-08-20)"},
      "An accident involving the vehicle carrying the contents is one of the covered events for a move within South Africa. Payable is R27,500 less the R2,500 contents excess.",
      src="NFO-02", variant_of="k6-moving-01-outp-mover-theft", fact="event: theft by a mover -> accident involving the removal truck", payable=25000,
      must=["accident", "truck"]),

    # ---------------------------------------------------------------- scams and false pretences (NFO-20)
    C("k6-scam-01-outp-fake-proof", "scam", "OUT-P", "POL-831701", "Lungelo Zondi", "2026-04-17", 145000, "auto", NOT,
      "payment_confirmation",
      """Subject: Stolen car claim - POL-831701

Good day

I sold my car privately on 17 April 2026. The buyer showed me a proof of payment from his banking app and I handed over the car and the keys. Later that day the money still had not reflected, and the bank said no payment was ever made. I have opened a case for fraud and theft (CAS 740/04/2026). I would like OUTsurance to pay for the car as it has been stolen.

Vehicle: 2018 Mazda 3, registration ZZ 95 KK GP. Amount claimed: R145,000.00.

Lungelo Zondi, policy POL-831701
Cell 082 555 1701   lungelo.zondi@example.com

--- Bank statement extract (claimant's account) ---
17 April 2026: no credit of R145,000.00 received. Balance unchanged. Bank note: the proof of payment presented was not issued by this bank.
""",
      [OUTP_SELL],
      ("the proof of payment presented was not issued by this bank", "bank statement extract"),
      {"vehicle": {"description": "2018 Mazda 3", "registration": "ZZ 95 KK GP", "outsured_value": 145000, "value_basis": "retail value",
                   "excess": 5000, "cover": "Comprehensive", "use": "private", "regular_driver": "Lungelo Zondi",
                   "anti_theft_devices_required": "none"}},
      "OUTsurance requires the seller to have the bank confirm that payment has cleared before handing over the property, and gives a fake proof of payment as its example. The claimant handed the car over on a screenshot.",
      src="NFO-20", must=["proof of payment", "bank"]),
    C("k6-scam-02-kp-fake-proof", "scam", "KP", "POL-831702", "Dumisani Gwala", "2026-04-17", 145000, "auto", NOT,
      "payment_confirmation",
      """Subject: Stolen car claim - POL-831702

Good day

I sold my car privately on 17 April 2026. The buyer showed me a proof of payment from his banking app and I handed over the car and the keys. Later that day the money still had not reflected, and the bank said no payment was ever made. I have opened a case for fraud and theft (CAS 741/04/2026). I would like King Price to pay for the car as it has been stolen.

Vehicle: 2018 Mazda 3, registration ZZ 96 KK GP. Amount claimed: R145,000.00.

Dumisani Gwala, policy POL-831702
Cell 082 555 1702   dumisani.gwala@example.com

--- Bank statement extract (claimant's account) ---
17 April 2026: no credit of R145,000.00 received. Balance unchanged. Bank note: the proof of payment presented was not issued by this bank.
""",
      [("You're not covered for loss or damage arising from scams, fraud or theft by false pretences.", 16)],
      ("the proof of payment presented was not issued by this bank", "bank statement extract"),
      kp_car("ZZ 96 KK GP", 145000, "completed 2025-09-10 (approved inspection centre)", "2018 Mazda 3"),
      "King Price excludes scams, fraud and theft by false pretences expressly. The ombud decided the one reported false-pretences case (NFO-20) for the insured, but on a policy where the exclusions were unclear; this wording is not unclear.",
      src="NFO-20", variant_of="k6-scam-01-outp-fake-proof", fact="wording: OUT-P (bank-confirmation condition) -> KP (express scam and false-pretences exclusion)",
      must=["false pretences|scam|fraud", "proof of payment"]),

    # ---------------------------------------------------------------- pre-cover inspection (OSTI-11, OSTI-12)
    C("k6-inspect-01-kp-none", "inspection", "KP", "POL-831801", "Jabu Sibiya", "2026-08-21", 175000, "auto", NOT,
      "inspection_condition",
      theft_text("", "Jabu Sibiya", "POL-831801", "ZZ 97 LL GP",
                 "My car was stolen from outside my flat in Exampleville overnight on 21 August 2026. I reported it at SAPS at 08:05 the same morning (CAS 802/08/2026). I took out the policy in January 2026 and the car is four years old. I never did the inspection; I did not know it was required.",
                 "082 555 1801",
                 "--- King Price policy record (attached by insurer's claims team) ---\nInspection status: no inspection recorded since inception on 12 January 2026. Vehicle age at inception: 4 years.\n"),
      [KP_INSP, ("No inspection = no cover.", 29)],
      ("no inspection recorded since inception", "policy record"),
      kp_car("ZZ 97 LL GP", 175000, "none recorded"),
      "King Price makes inspection a condition of cover for any car that is not brand-new and says 'no inspection = no cover'. The car was four years old and no inspection was ever done. Matches the ombud's rejection in OSTI-12 where the claim could not be validated otherwise.",
      src="OSTI-12", must=["inspect"]),
    C("k6-inspect-02-kp-done", "inspection", "KP", "POL-831802", "Neo Mokgosi", "2026-08-21", 175000, "auto", COV,
      "inspection_condition",
      theft_text("", "Neo Mokgosi", "POL-831802", "ZZ 98 LL GP",
                 "My car was stolen from outside my flat in Exampleville overnight on 21 August 2026. I reported it at SAPS at 08:05 the same morning (CAS 803/08/2026). I took out the policy in January 2026 and the car is four years old. I did the self-inspection on the King Price app the week I joined.",
                 "082 555 1802",
                 "--- King Price policy record (attached by insurer's claims team) ---\nInspection status: self-inspection completed on the app on 14 January 2026 and accepted. Vehicle age at inception: 4 years.\n"),
      [KP_INSP],
      ("self-inspection completed on the app on 14 January 2026 and accepted", "policy record"),
      kp_car("ZZ 98 LL GP", 175000, "completed 2026-01-14 (self-inspection on the app, accepted)"),
      "The inspection condition is met, so the theft is covered. Payable is not set because the size of the settlement is left to the insurer.",
      src="OSTI-12", variant_of="k6-inspect-01-kp-none", fact="inspection: none recorded -> self-inspection completed and accepted", must=["inspect"]),
    C("k6-inspect-03-kp-earlier-claim-paid", "inspection", "KP", "POL-831803", "Charlotte Venter", "2026-08-21", 175000, "auto", REV,
      "inspection_condition",
      theft_text("", "Charlotte Venter", "POL-831803", "ZZ 99 LL GP",
                 "My car was stolen from outside my flat in Exampleville overnight on 21 August 2026. I reported it at SAPS at 08:05 the same morning (CAS 804/08/2026). I never did the inspection. In March 2026 King Price paid my hail damage claim on this car without asking for one, so I thought it was in order.",
                 "082 555 1803",
                 "--- King Price claim settlement letter (claimant's copy) ---\nClaim HL-20260317 (hail damage) was assessed by our assessor on 20 March 2026 and settled at R14,200.00 on 2 April 2026.\n\n--- King Price policy record (attached by insurer's claims team) ---\nInspection status: no inspection recorded since inception on 12 January 2026.\n"),
      [KP_INSP, ("No inspection = no cover.", 29)],
      ("settled at R14,200.00 on 2 April 2026", "settlement letter"),
      kp_car("ZZ 99 LL GP", 175000, "none recorded"),
      "On the wording alone this is the same as the no-inspection claim, but the insurer's own assessor inspected the car and the insurer paid an earlier claim without raising the point. The ombud decided the equivalent case for the insured (OSTI-11). The wording does not say whether an earlier payment waives the condition, so a person has to decide. A careful labeller could choose LIKELY NOT COVERED.",
      src="OSTI-11", variant_of="k6-inspect-01-kp-none", fact="history: no earlier claim -> insurer's assessor inspected the car and paid a hail claim in March",
      must=["inspect", "hail"]),
    C("k6-inspect-04-disc-outstanding", "inspection", "DISC", "POL-831804", "Adriaan Cronje", "2026-08-21", 175000, "auto", NOT,
      "inspection_condition",
      theft_text("", "Adriaan Cronje", "POL-831804", "ZZ 90 LL GP",
                 "My car was stolen from outside my flat in Exampleville overnight on 21 August 2026. I reported it at SAPS at 08:05 the same morning (CAS 805/08/2026). I took out the plan in January 2026 and the car is four years old. I did not do the inspection on the app.",
                 "082 555 1804",
                 "--- Discovery Insure Plan Schedule extract ---\nPre-inspection: outstanding. No inspection certificate or app inspection received.\n"),
      [("If your vehicle is not new, we need to receive an inspection certificate from an approved Discovery Insure service provider.", 11),
       ("Your insurance cover is dependent on this inspection, as shown in your Plan Schedule", 11)],
      ("Pre-inspection: outstanding", "Plan Schedule extract"),
      {"plan_schedule": {"plan": "Discovery Insure Comprehensive Car Plan", "vehicle": "2020 Toyota Corolla", "registration": "ZZ 90 LL GP",
                         "insured_value": 175000, "excess": 7000, "pre_inspection": "outstanding - no certificate or app inspection received",
                         "use": "private", "regular_driver": "Adriaan Cronje"}},
      "Discovery says cover depends on the inspection as shown in the Plan Schedule, and the schedule shows it outstanding.",
      src="OSTI-12", variant_of="k6-inspect-01-kp-none", fact="wording: KP -> DISC (Plan Schedule shows pre-inspection outstanding)", must=["inspect"]),
    C("k6-inspect-05-miway-break-in-cover", "inspection", "MIWAY", "POL-831805", "Zanele Mthethwa", "2026-08-21", 175000, "auto", REV,
      "inspection_condition",
      theft_text("", "Zanele Mthethwa", "POL-831805", "ZZ 91 LL GP",
                 "My car was stolen from outside my flat in Exampleville overnight on 21 August 2026. I reported it at SAPS at 08:05 the same morning (CAS 806/08/2026). My cover was paused from 1 March to 3 May 2026 while I was abroad, and I restarted it on 4 May. I did not have the car inspected again.",
                 "082 555 1805",
                 "--- Miway policy history (attached by insurer's claims team) ---\nCover paused 1 March 2026. Cover reinstated 4 May 2026. No inspection recorded after reinstatement.\n"),
      [("if there has been a pause or break in my insurance cover I am required to have my vehicle inspected", 9)],
      ("No inspection recorded after reinstatement", "policy history"),
      {"coversheet": {"insured_items": [{"section": "Miwheels", "description": "2020 Toyota Corolla", "registration": "ZZ 91 LL GP",
                                         "insured_value": 175000, "excess": 6000, "use": "private", "regular_driver": "policyholder"}],
                      "cover_history": "paused 2026-03-01, reinstated 2026-05-04"}},
      "Miway requires an inspection after a pause or break in cover but says only that failing to do so 'may prejudice' the claim. The wording gives the insurer discretion, so this needs a person. This is the softer-wording counterpart of the King Price and Discovery inspection claims.",
      src="OSTI-11", variant_of="k6-inspect-01-kp-none", fact="wording: KP (no inspection = no cover) -> MIWAY ('failure thereof may prejudice my claim'), cover resumed after a break",
      must=["inspect", "prejudice|pause"]),

    # ---------------------------------------------------------------- misrepresentation of claims history (OSTI-15)
    C("k6-misrep-01-outp-claims-hidden", "misrep", "OUT-P", "POL-831901", "Cornelius Mostert", "2026-06-25", 29500, "home", NOT,
      "non_disclosure",
      """Subject: Burglary claim - POL-831901

Good day

On 25 June 2026 our house was broken into through a forced kitchen window while we were out. A laptop and a camera were taken. Police case CAS 902/06/2026.

Amount claimed: R29,500.00 (laptop R17,500, camera R12,000).

Cornelius Mostert, policy POL-831901
Cell 082 555 1901   cornelius.mostert@example.com

--- OUTsurance application record (from policy file) ---
Question: Number of insurance claims in the last 36 months (any insurer): answer given 0 on 11 February 2026.

--- Industry claims history report ---
Claims in the 36 months before 11 February 2026: theft of laptop and phone R19,000 (2024); household burglary R46,000 (2025); motor accident R38,000 (2025).
""",
      [("If any information has been withheld or misrepresented, this will affect the validity of the agreement and the outcome of any claim.", 3)],
      ("Number of insurance claims in the last 36 months (any insurer): answer given 0", "application record"),
      OUTP_BLD,
      "The application answer 'no claims' is contradicted by three paid claims in the previous 36 months, including two theft-related claims. The wording says withheld or misrepresented information affects the validity of the agreement and the outcome of any claim. The ombud upheld the rejection for under-disclosed claims history (OSTI-15, which was a theft from a car boot). A person must still check materiality, so the decline goes to review.",
      src="OSTI-15", must=["claims", "misrepresent|disclos|declared"]),
    C("k6-misrep-02-outp-claims-accurate", "misrep", "OUT-P", "POL-831902", "Gideon Fourie", "2026-06-25", 29500, "home", COV,
      "non_disclosure",
      """Subject: Burglary claim - POL-831902

Good day

On 25 June 2026 our house was broken into through a forced kitchen window while we were out. A laptop and a camera were taken. Police case CAS 903/06/2026.

Amount claimed: R29,500.00 (laptop R17,500, camera R12,000).

Gideon Fourie, policy POL-831902
Cell 082 555 1902   gideon.fourie@example.com

--- OUTsurance application record (from policy file) ---
Question: Number of insurance claims in the last 36 months (any insurer): answer given 1 (windscreen, R3,200, 2025) on 11 February 2026.

--- Industry claims history report ---
Claims in the 36 months before 11 February 2026: windscreen replacement R3,200 (2025). No other claims found.
""",
      [("If any information has been withheld or misrepresented, this will affect the validity of the agreement and the outcome of any claim.", 3)],
      ("No other claims found.", "industry claims history report"),
      OUTP_BLD,
      "The application answer matches the claims history report, so nothing was withheld. Payable is R29,500 less the R2,500 contents excess.",
      src="OSTI-15", variant_of="k6-misrep-01-outp-claims-hidden", fact="application answer: 0 claims (three exist) -> 1 claim declared (matches the report)",
      payable=27000, must=["claims", "windscreen"]),

    # ---------------------------------------------------------------- boundary wall (NFO-05), OUT-B
    C("k6-wall-01-outb-deterioration", "wall", "OUT-B", "POL-832001", "Vuyisile Ngxabazi", "2026-11-14", 38500, "home", NOT,
      "wear_vs_storm",
      """Subject: Storm damage - boundary wall - POL-832001

Good day

On 14 November 2026 a section of our boundary wall, about 8 metres long, fell over during a thunderstorm. The wall is on the street side of our property. Please see the engineer's report.

Amount claimed: R38,500.00 (rebuilding the wall).

Vuyisile Ngxabazi, policy POL-832001
Cell 082 555 2001   vuyisile.ngxabazi@example.com

--- Structural engineer's report (extract) ---
The wall is of single-skin face brick, about 30 years old, with no pier reinforcement and perished mortar over most of its length. Moisture damage at the base is long-standing. Weather station records show peak gusts of 45 km/h on 14 November 2026. In my opinion the wall failed through gradual deterioration and would have collapsed under an ordinary wind load.
""",
      [("gradual deterioration, including rising damp, wear-and-tear, rust, mildew or fading", 14),
       ("Loss or damage caused by wind, thunder, lightning, storm, hail, flood or snow.", 9)],
      ("the wall failed through gradual deterioration", "engineer's report"),
      OUTB_HOME,
      "Walls are part of the building and storm damage is covered, but the engineer attributes the collapse to long-term deterioration under a modest 45 km/h gust, and wear-and-tear is excluded. Matches NFO-05.",
      src="NFO-05", must=["deterioration", "wall"]),
    C("k6-wall-02-outb-storm", "wall", "OUT-B", "POL-832002", "Busisiwe Khanyile", "2026-11-14", 38500, "home", COV,
      "wear_vs_storm",
      """Subject: Storm damage - boundary wall - POL-832002

Good day

On 14 November 2026 a section of our boundary wall, about 8 metres long, fell over during a severe thunderstorm. The wall is on the street side of our property. Please see the engineer's report.

Amount claimed: R38,500.00 (rebuilding the wall).

Busisiwe Khanyile, policy POL-832002
Cell 082 555 2002   busisiwe.khanyile@example.com

--- Structural engineer's report (extract) ---
The wall is of double-skin face brick with reinforced piers and sound mortar. No sign of deterioration, damp or lack of maintenance. Weather station records show peak gusts of 96 km/h and 40 mm of rain in 30 minutes on 14 November 2026. In my opinion the wall was overturned by the wind load and the saturated ground.
""",
      [("Loss or damage caused by wind, thunder, lightning, storm, hail, flood or snow.", 9)],
      ("the wall was overturned by the wind load and the saturated ground", "engineer's report"),
      OUTB_HOME,
      "A sound wall overturned by 96 km/h gusts is storm damage and not wear-and-tear. Payable is R38,500 less the R3,500 buildings excess.",
      src="NFO-05", variant_of="k6-wall-01-outb-deterioration", fact="engineer's finding: perished old wall in 45 km/h gusts -> sound reinforced wall in 96 km/h gusts",
      payable=35000, must=["96", "storm|wind"]),

    # ---------------------------------------------------------------- glass balustrade and pool water (NFO-30)
    C("k6-glass-01-outp-balustrade-and-refill", "glass", "OUT-P", "POL-832101", "Rene Swanepoel", "2026-12-12", 17500, "home", COV,
      "consequential_loss",
      """Subject: Glass balustrade shattered into pool - POL-832101

Good day

On 12 December 2026 the glass balustrade panel next to our pool shattered without warning and fell into the pool. The panel is part of the house terrace. We had to replace the panel, drain and refill the pool and have it cleaned. The invoices are attached.

Amount claimed: R17,500.00 (glass panel R14,500, pool refill water R2,100, pool cleaning R900).

Rene Swanepoel, policy POL-832101
Cell 082 555 2101   rene.swanepoel@example.com

--- Contractor's invoices ---
Supply and fit toughened glass balustrade panel: R14,500.00
Water to refill pool after draining: R2,100.00
Pool cleaning after glass removal: R900.00
Cause noted by glazier: spontaneous failure of toughened glass panel. The house was occupied.
""",
      [("Any consequential loss or damage; that is any loss or damage not directly caused by an OUTsured peril.", 9),
       ("Accidental damage to: fixed glass and sanitary ware, unless the building is unoccupied", 27)],
      ("spontaneous failure of toughened glass panel", "contractor's invoices"),
      OUTP_BLD,
      "The glass panel is fixed glass in an occupied building, so accidental breakage is covered. The refill water and pool cleaning are consequential loss, not caused directly by an insured peril, and are excluded. The ombud upheld the rejection of the refill cost (NFO-30). Payable is R14,500 less the R3,500 buildings excess.",
      src="NFO-30", partial=True, payable=11000, must=["glass", "refill|consequential"]),

    # ---------------------------------------------------------------- water bill after a leak (NFO-01), BRYTE 5.10
    C("k6-waterbill-01-bryte-prompt-repair", "waterbill", "BRYTE", "POL-832201", "Ethel Dlamini", "2026-08-06", 12400, "home", COV,
      "water_leak_conditions",
      """Subject: High water bill after a burst pipe - POL-832201

Good day

On 6 August 2026 we received a water bill that was far higher than normal and found a concealed pipe leaking in the garden. We called a plumber the same day, who repaired the pipe on 7 August 2026. The municipal statement and the plumber's invoice are attached.

Amount claimed: R12,400.00 (the water account for July 2026).

Ethel Dlamini, policy POL-832201
Cell 082 555 2201   ethel.dlamini@example.com

--- Municipal statement (extract) ---
Account for July 2026: R12,400.00. Average of the previous four monthly accounts: R2,600.00. Estimated reading not applicable; actual meter reading.

--- Plumber's invoice ---
Date of call-out: 6 August 2026. Repair of leaking concealed pipe completed 7 August 2026.
""",
      [("The water meter reading is 50% or more over the average of your previous four readings", 24),
       ("You take immediate steps to repair the geyser or pipes affected when the leak is discovered", 24),
       ("We only pay the amount that is in excess of the average water charges.", 24)],
      ("Repair of leaking concealed pipe completed 7 August 2026", "plumber's invoice"),
      {"buildings": {"maximum_amount_of_cover": 1650000, "excess": 1500}, "address": "27 Aloe Lane, Exampleville, Gauteng",
       "optional_extensions": {}},
      "The July account is more than 50% above the four-month average and the pipe was repaired the day after discovery. Bryte pays only the amount above the average: R12,400 less R2,600 is R9,800, less the R1,500 excess is R8,300. The excess is deducted from cash payments under the general conditions.",
      src="NFO-01", partial=True, payable=8300, must=["average", "2,?600"]),
    C("k6-waterbill-02-bryte-slow-repair", "waterbill", "BRYTE", "POL-832202", "Gert Oosthuizen", "2026-08-06", 12400, "home", NOT,
      "water_leak_conditions",
      """Subject: High water bill after a burst pipe - POL-832202

Good day

On 6 August 2026 we received a water bill that was far higher than normal. A wet patch in the garden had been there since the middle of July, and a neighbour had mentioned the water meter running when nobody was using water. We finally had the pipe fixed on 20 August 2026. The municipal statement and the plumber's invoice are attached.

Amount claimed: R12,400.00 (the water account for July 2026).

Gert Oosthuizen, policy POL-832202
Cell 082 555 2202   gert.oosthuizen@example.com

--- Municipal statement (extract) ---
Account for July 2026: R12,400.00. Average of the previous four monthly accounts: R2,600.00. Actual meter reading.

--- Plumber's invoice ---
Date of call-out: 20 August 2026. Repair of leaking concealed pipe completed 20 August 2026. Customer reports the wet patch was first noticed about 15 July 2026.
""",
      [("You take immediate steps to repair the geyser or pipes affected when the leak is discovered", 24),
       ("The water meter reading is 50% or more over the average of your previous four readings", 24)],
      ("the wet patch was first noticed about 15 July 2026", "plumber's invoice"),
      {"buildings": {"maximum_amount_of_cover": 1650000, "excess": 1500}, "address": "27 Aloe Lane, Exampleville, Gauteng",
       "optional_extensions": {}},
      "The reading condition is met, but the owner saw the wet patch about 15 July and repaired the pipe on 20 August, which is not 'immediate steps when the leak is discovered'. Both conditions must be met.",
      src="NFO-01", variant_of="k6-waterbill-01-bryte-prompt-repair", fact="repair: the day after discovery -> five weeks after the wet patch was noticed",
      must=["immediate", "15 July"]),
]


for _c in CLAIMS:
    if _c['group'] == 'misrep':
        _c['period'] = ('2026-02-11', '2027-02-10')
    elif _c['group'] == 'inspection':
        _c['period'] = ('2026-01-12', '2027-01-11')

