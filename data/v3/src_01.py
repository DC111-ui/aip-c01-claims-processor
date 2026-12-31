from v3_common import C, COV, REV, NOT, sig

GROUP_SPLIT = {"kettle": "dev", "unoccupied": "heldout", "police": "dev"}

OUTP_HOME = {"address": "27 Aloe Lane, Exampleville, Gauteng", "sections": {
    "buildings": {"insured": True, "outsured_value": 1850000, "excess": 3500},
    "contents": {"insured": True, "outsured_value": 420000, "excess": 2500}},
    "optional_cover": [], "out_and_about": "not taken"}

CLAIMS = [
    # ---------------------------------------------------------------- kettle (NFO-07)
    C("k6-kettle-01-outp-kettle", "kettle", "OUT-P", "POL-830101", "Naledi Mokoena", "2026-05-14", 3200, "home", NOT,
      "closed_list_exclusion",
      """Subject: Contents claim - damaged kettle - POL-830101

Good day

On 14 May 2026 my premium stainless steel kettle slipped out of my hand and fell onto the kitchen floor. The lid and hinge are bent and it cannot be repaired. I would like to claim for a replacement kettle. The insured address is 27 Aloe Lane, Exampleville.

Amount claimed: R3,200.00 (replacement price from the retailer's quote).

Naledi Mokoena, policy POL-830101
Cell 082 555 0101   naledi.mokoena@example.com

--- Retailer's replacement quote and assessor's note ---
Item: electric kettle, 1.7 litre, stainless steel. Replacement price R3,200.00.
Assessor's note: lid and hinge bent beyond repair after the kettle was dropped on the tiled floor. The damage is accidental. No fire, theft or water damage involved.
""",
      [("There is no cover for accidental breakage to any other items.", 38),
       ("Accidental breakage of television sets, mirrors or glass forming part of any furniture.", 38)],
      ("the kettle was dropped on the tiled floor", "assessor's note"),
      OUTP_HOME,
      "Accidental damage to contents is covered only for TVs, mirrors and glass in furniture. A dropped kettle is outside the closed list, so the outcome follows the ornament example in the wording. The ombud upheld the rejection in the same situation (NFO-07).",
      src="NFO-07", must=["kettle", "accidental", "television|ornament|any other items"]),
    C("k6-kettle-02-outp-tv", "kettle", "OUT-P", "POL-830102", "Pieter Jacobs", "2026-05-20", 9400, "home", COV,
      "closed_list_exclusion",
      """Subject: Contents claim - cracked television - POL-830102

Good day

My son knocked our television off its stand on 20 May 2026 and the screen cracked. The set no longer shows a picture. Please see the repairer's report. The insured address is 27 Aloe Lane, Exampleville.

Amount claimed: R9,400.00

Pieter Jacobs, policy POL-830102
Cell 082 555 0102   pieter.jacobs@example.com

--- Repairer's report ---
Item: 55-inch LED television. Screen cracked after the set was knocked off its stand. The panel cannot be repaired economically. Replacement of the set recommended at R9,400.00.
""",
      [("Accidental breakage of television sets, mirrors or glass forming part of any furniture.", 38)],
      ("Screen cracked after the set was knocked off its stand", "repairer's report"),
      OUTP_HOME,
      "Same wording and same kind of accident as the kettle claim, but the item is a television, which is on the closed list. Payable is the claim less the R2,500 contents excess.",
      src="NFO-07", variant_of="k6-kettle-01-outp-kettle", fact="item broken: kettle -> television", payable=6900,
      must=["television", "2,?500|excess"]),
    C("k6-kettle-03-bryte-kettle-option", "kettle", "BRYTE", "POL-830103", "Zodwa Ndlovu", "2026-05-14", 3200, "home", COV,
      "optional_cover_on_schedule",
      """Subject: Household contents claim - dropped kettle - POL-830103

Good day

My stainless steel kettle fell from the counter on 14 May 2026 and the lid and hinge are bent beyond repair. Please pay for a replacement. The home is 27 Aloe Lane, Exampleville.

Amount claimed: R3,200.00

Zodwa Ndlovu, policy POL-830103
Cell 082 555 0103   zodwa.ndlovu@example.com

--- Assessor's note ---
Kettle, 1.7 litre, stainless steel. Lid and hinge bent beyond repair after the kettle was dropped on the tiled floor. Accidental damage. Replacement price R3,200.00.
""",
      [("6.1 Accidental damage not otherwise insured We pay up to the maximum amount of cover for accidental damage to the household contents in the home that is not otherwise insured.", 39),
       ("Where we pay you a cash amount to settle your claim, we take off the excess from the amount we pay to you.", 8)],
      ("the kettle was dropped on the tiled floor", "assessor's note"),
      {"household_contents": {"maximum_amount_of_cover": 300000, "excess": 1500},
       "buildings": {"insured": False},
       "optional_extensions": {"6.1 Accidental damage not otherwise insured": "bought, extra premium charged"},
       "burglar_alarm": "none", "tracking_device": "not applicable"},
      "Bryte pays accidental damage to contents only through optional extension 6.1, and only if it is on the schedule. This schedule shows the extension was bought, and a kettle is not in the 6.1 list of excluded items. The same facts under OUT-P are not covered.",
      src="NFO-07", variant_of="k6-kettle-01-outp-kettle", fact="wording and schedule: OUT-P closed list -> BRYTE with optional extension 6.1 bought",
      payable=1700, must=["6\\.1", "optional|schedule", "excess"]),
    C("k6-kettle-04-bryte-no-option", "kettle", "BRYTE", "POL-830104", "Kagiso Radebe", "2026-05-14", 3200, "home", NOT,
      "optional_cover_on_schedule",
      """Subject: Household contents claim - dropped kettle - POL-830104

Good day

My stainless steel kettle fell from the counter on 14 May 2026 and the lid and hinge are bent beyond repair. Please pay for a replacement. The home is 27 Aloe Lane, Exampleville.

Amount claimed: R3,200.00

Kagiso Radebe, policy POL-830104
Cell 082 555 0104   kagiso.radebe@example.com

--- Assessor's note ---
Kettle, 1.7 litre, stainless steel. Lid and hinge bent beyond repair after the kettle was dropped on the tiled floor. Accidental damage. Replacement price R3,200.00.
""",
      [("You only have this cover if you bought it and it is shown on the schedule.", 39),
       ("6.1 Accidental damage not otherwise insured We pay up to the maximum amount of cover for accidental damage to the household contents in the home that is not otherwise insured.", 39)],
      ("the kettle was dropped on the tiled floor", "assessor's note"),
      {"household_contents": {"maximum_amount_of_cover": 300000, "excess": 1500},
       "buildings": {"insured": False},
       "optional_extensions": {"6.1 Accidental damage not otherwise insured": "not bought"},
       "burglar_alarm": "none", "tracking_device": "not applicable"},
      "Identical to the previous Bryte claim except the schedule says extension 6.1 was not bought, so there is no accidental-damage cover to rely on.",
      src="NFO-07", variant_of="k6-kettle-03-bryte-kettle-option", fact="schedule: extension 6.1 bought -> not bought",
      must=["6\\.1", "not bought|schedule"]),

    # ---------------------------------------------------------------- unoccupied home (NFO-17)
    C("k6-unocc-01-outp-50days", "unoccupied", "OUT-P", "POL-830201", "Thandeka Sithole", "2026-08-24", 42600, "home", COV,
      "unoccupied_day_count",
      """Subject: Burglary claim - POL-830201

Good day

We were abroad from 5 July 2026 and returned on 24 August 2026, so the house was empty for 50 days. When we came home the kitchen window was forced open and the TV, a laptop, a sound system and a camera were gone. The police have a case open (CAS 118/08/2026, Exampleville SAPS). The insured address is 27 Aloe Lane, Exampleville.

Amount claimed: R42,600.00 (TV R18,500, laptop R14,900, sound system R6,200, camera R3,000).

Thandeka Sithole, policy POL-830201
Cell 082 555 0201   thandeka.sithole@example.com

--- SAPS case registration (copy) ---
Complainant reports a house break-in discovered on 24 August 2026. Point of entry: kitchen window, burglar bars cut. The occupants were abroad from 5 July 2026 to 24 August 2026 (50 days). Case registered 24 August 2026.
""",
      [("where there are people living in the building but it is unoccupied for more than 60 consecutive days", 27)],
      ("(50 days)", "SAPS case registration"),
      OUTP_HOME,
      "The theft exclusion applies when people live in the home but it is unoccupied for more than 60 consecutive days. Fifty days is under the limit and there are visible signs of forced entry. Payable is the claim less the R2,500 contents excess. NFO ruling T77.23 went the insurer's way only because 'unoccupied' was undefined in that policy; here it is defined by a day count.",
      src="NFO-17", payable=40100, must=["50 days", "60 consecutive days|60 days", "forced"]),
    C("k6-unocc-02-outp-75days", "unoccupied", "OUT-P", "POL-830202", "Lerato Dube", "2026-08-22", 42600, "home", NOT,
      "unoccupied_day_count",
      """Subject: Burglary claim - POL-830202

Good day

We were abroad from 8 June 2026 and returned on 22 August 2026, so the house was empty for 75 days. When we came home the kitchen window was forced open and the TV, a laptop, a sound system and a camera were gone. The police have a case open (CAS 131/08/2026, Exampleville SAPS). The insured address is 27 Aloe Lane, Exampleville.

Amount claimed: R42,600.00 (TV R18,500, laptop R14,900, sound system R6,200, camera R3,000).

Lerato Dube, policy POL-830202
Cell 082 555 0202   lerato.dube@example.com

--- SAPS case registration (copy) ---
Complainant reports a house break-in discovered on 22 August 2026. Point of entry: kitchen window, burglar bars cut. The occupants were abroad from 8 June 2026 to 22 August 2026 (75 days). Case registered 22 August 2026.
""",
      [("where there are people living in the building but it is unoccupied for more than 60 consecutive days", 27)],
      ("(75 days)", "SAPS case registration"),
      OUTP_HOME,
      "Same claim as the 50-day one with the absence lengthened to 75 days, which is over the 60-day limit in the theft exclusion.",
      src="NFO-17", variant_of="k6-unocc-01-outp-50days", fact="days unoccupied: 50 -> 75", must=["75 days", "60 consecutive days|60 days"]),
    C("k6-unocc-03-kp-50days", "unoccupied", "KP", "POL-830203", "Johan Pretorius", "2026-08-24", 42600, "home", NOT,
      "unoccupied_day_count",
      """Subject: Burglary claim - POL-830203

Good day

We were abroad from 5 July 2026 and returned on 24 August 2026, so the house was empty for 50 days. When we came home the kitchen window was forced open and the TV, a laptop, a sound system and a camera were gone. The police have a case open (CAS 119/08/2026, Exampleville SAPS). The insured address is 27 Aloe Lane, Exampleville.

Amount claimed: R42,600.00 (TV R18,500, laptop R14,900, sound system R6,200, camera R3,000).

Johan Pretorius, policy POL-830203
Cell 082 555 0203   johan.pretorius@example.com

--- SAPS case registration (copy) ---
Complainant reports a house break-in discovered on 24 August 2026. Point of entry: kitchen window, burglar bars cut. The occupants were abroad from 5 July 2026 to 24 August 2026 (50 days). Case registered 24 August 2026.
""",
      [("You're not covered for theft if the building is unoccupied for more than 45 days in a row", 97),
       ("Let us know if your home will be unoccupied for any period longer than 45 days in a row.", 19)],
      ("(50 days)", "SAPS case registration"),
      {"sections": {"home_contents": {"insured": True, "insured_value": 420000, "excess": 2500},
                    "buildings": {"insured": True, "insured_value": 1850000, "excess": 3500}},
       "address": "27 Aloe Lane, Exampleville, Gauteng", "unoccupied_extension": "none"},
      "King Price uses 45 days, OUTsurance 60. The same 50-day absence is covered under OUT-P and not covered under King Price.",
      src="NFO-17", variant_of="k6-unocc-01-outp-50days", fact="wording: OUT-P (60 days) -> KP (45 days)", must=["50 days", "45 days"]),
    C("k6-unocc-04-kp-12days", "unoccupied", "KP", "POL-830204", "Ayanda Zulu", "2026-08-02", 42600, "home", COV,
      "unoccupied_day_count",
      """Subject: Burglary claim - POL-830204

Good day

We were on holiday from 21 July 2026 and came back on 2 August 2026, so the house was empty for 12 days. On our return the kitchen window had been forced and the TV, a laptop, a sound system and a camera were gone. The police have a case open (CAS 044/08/2026, Exampleville SAPS). The insured address is 27 Aloe Lane, Exampleville.

Amount claimed: R42,600.00 (TV R18,500, laptop R14,900, sound system R6,200, camera R3,000).

Ayanda Zulu, policy POL-830204
Cell 082 555 0204   ayanda.zulu@example.com

--- SAPS case registration (copy) ---
Complainant reports a house break-in discovered on 2 August 2026. Point of entry: kitchen window, frame damaged, visible signs of forced entry. Occupants were away 21 July 2026 to 2 August 2026 (12 days).
""",
      [("There must be visible signs of forced entry into, or exit from, the building.", 97),
       ("You're not covered for theft if the building is unoccupied for more than 45 days in a row", 97)],
      ("visible signs of forced entry", "SAPS case registration"),
      {"sections": {"home_contents": {"insured": True, "insured_value": 420000, "excess": 2500},
                    "buildings": {"insured": True, "insured_value": 1850000, "excess": 3500}},
       "address": "27 Aloe Lane, Exampleville, Gauteng", "unoccupied_extension": "none"},
      "A short absence (12 days) is far below the 45-day limit and the police report records forced entry, so the theft is covered. This is the situation the ombud treated as 'unoccupied' when the policy did not define the word.",
      src="NFO-17", variant_of="k6-unocc-03-kp-50days", fact="days unoccupied: 50 -> 12", payable=40100,
      must=["12 days", "forced"]),

    # ---------------------------------------------------------------- police report timing (OSTI-02)
    C("k6-police-01-outp-10h", "police", "OUT-P", "POL-830301", "Sibusiso Khoza", "2026-09-12", 186500, "auto", COV,
      "notification_time_limit",
      """Subject: Stolen car claim - POL-830301

Good day

My car was stolen from my driveway overnight on 12 September 2026. I found the space empty at 05:50 and the gate had been forced. I went to Exampleville SAPS and opened a case at 15:40 the same day, because I first had to arrange transport and my phone was in the car. SAPS case CAS 201/09/2026.

Vehicle: 2021 Toyota Corolla Cross, registration ZZ 10 AA GP. Insured retail value R186,500.

Amount claimed: R186,500.00

Sibusiso Khoza, policy POL-830301
Cell 082 555 0301   sibusiso.khoza@example.com

--- SAPS case registration (copy) ---
Theft of motor vehicle reported at Exampleville SAPS on 12 September 2026 at 15:40. Complainant states the vehicle was last seen on 11 September 2026 at 21:00 and found missing at 05:50 on 12 September 2026.
""",
      [("report any lost items, fire, theft, hijack (including attempted theft or hijack) or damage caused intentionally to the police within 24 hours of the incident", 6)],
      ("reported at Exampleville SAPS on 12 September 2026 at 15:40", "SAPS case registration"),
      {"vehicle": {"description": "2021 Toyota Corolla Cross", "registration": "ZZ 10 AA GP", "outsured_value": 186500,
                   "value_basis": "retail value", "excess": 6000, "cover": "Comprehensive", "use": "private",
                   "regular_driver": "Sibusiso Khoza", "anti_theft_devices_required": "none"}},
      "OUTsurance asks for a police report within 24 hours. The theft was reported about 10 hours after discovery and 18.5 hours after the car was last seen, so the condition is met. The Briefcase case (a 12-hour delay under a 'tell the police immediately' clause) went the insured's way.",
      src="OSTI-02", payable=180500, must=["15:40|10 hours", "24 hours"]),
    C("k6-police-02-outp-40h", "police", "OUT-P", "POL-830302", "Mpho Mahlangu", "2026-09-12", 186500, "auto", REV,
      "notification_time_limit",
      """Subject: Stolen car claim - POL-830302

Good day

My car was stolen from my driveway overnight on 12 September 2026. I found the space empty at 06:10 and the gate had been forced. I was away for a family wedding that weekend and only reached the police station on Sunday night, 13 September, at 22:30. SAPS case CAS 233/09/2026.

Vehicle: 2021 Toyota Corolla Cross, registration ZZ 11 AA GP. Insured retail value R186,500.

Amount claimed: R186,500.00

Mpho Mahlangu, policy POL-830302
Cell 082 555 0302   mpho.mahlangu@example.com

--- SAPS case registration (copy) ---
Theft of motor vehicle reported at Exampleville SAPS on 13 September 2026 at 22:30. Complainant states the vehicle was found missing at 06:10 on 12 September 2026.
""",
      [("report any lost items, fire, theft, hijack (including attempted theft or hijack) or damage caused intentionally to the police within 24 hours of the incident", 6),
       ("If you fail to meet these responsibilities, your claim may be rejected.", 5)],
      ("reported at Exampleville SAPS on 13 September 2026 at 22:30", "SAPS case registration"),
      {"vehicle": {"description": "2021 Toyota Corolla Cross", "registration": "ZZ 11 AA GP", "outsured_value": 186500,
                   "value_basis": "retail value", "excess": 6000, "cover": "Comprehensive", "use": "private",
                   "regular_driver": "Mpho Mahlangu", "anti_theft_devices_required": "none"}},
      "The report came about 40 hours after discovery, outside the 24-hour period. The wording says a claim 'may be rejected' for failing a responsibility, so rejection is allowed but not automatic and a person has to weigh the reason and any prejudice. Needs review.",
      src="OSTI-02", variant_of="k6-police-01-outp-10h", fact="time to police report: about 10 hours -> about 40 hours", must=["40 hours|22:30", "24 hours", "may be rejected"]),
    C("k6-police-03-kp-10h", "police", "KP", "POL-830303", "Refilwe Naidoo", "2026-09-12", 186500, "auto", REV,
      "notification_time_limit",
      """Subject: Stolen car claim - POL-830303

Good day

My car was stolen from my driveway overnight on 12 September 2026. I found the space empty at 05:50 and the gate had been forced. I went to Exampleville SAPS and opened a case at 15:40 the same day, because I first had to arrange transport and my phone was in the car. SAPS case CAS 202/09/2026.

Vehicle: 2021 Toyota Corolla Cross, registration ZZ 12 AA GP. Insured value R186,500.

Amount claimed: R186,500.00

Refilwe Naidoo, policy POL-830303
Cell 082 555 0303   refilwe.naidoo@example.com

--- SAPS case registration (copy) ---
Theft of motor vehicle reported at Exampleville SAPS on 12 September 2026 at 15:40. Complainant states the vehicle was last seen on 11 September 2026 at 21:00 and found missing at 05:50 on 12 September 2026.
""",
      [("you must report it to the police immediately after becoming aware of the incident.", 21)],
      ("reported at Exampleville SAPS on 12 September 2026 at 15:40", "SAPS case registration"),
      {"vehicle": {"description": "2021 Toyota Corolla Cross", "registration": "ZZ 12 AA GP", "insured_value": 186500,
                   "cover": "Comprehensive car insurance", "excess": 6000, "use": "private",
                   "regular_driver": "Refilwe Naidoo", "tracking_device": "not a condition of cover",
                   "inspection": "completed 2025-11-03 (approved inspection centre)"}},
      "King Price says report 'immediately after becoming aware' and sets no number of hours or stated consequence. A delay of about 10 hours with an explanation is the situation the ombud decided for the insured in the 'tell the police immediately' cases, but the wording alone neither allows nor rejects it. Needs review. A careful labeller could read this as LIKELY COVERED.",
      src="OSTI-02", variant_of="k6-police-01-outp-10h", fact="wording: OUT-P (24 hours) -> KP ('immediately')", must=["15:40|10 hours", "immediately"]),
    C("k6-police-04-disc-10h", "police", "DISC", "POL-830304", "Bongani Mthembu", "2026-09-12", 186500, "auto", COV,
      "notification_time_limit",
      """Subject: Stolen car claim - POL-830304

Good day

My car was stolen from my driveway overnight on 12 September 2026. I found the space empty at 05:50 and the gate had been forced. I went to Exampleville SAPS and opened a case at 15:40 the same day, because I first had to arrange transport and my phone was in the car. SAPS case CAS 203/09/2026.

Vehicle: 2021 Toyota Corolla Cross, registration ZZ 13 AA GP. Insured value R186,500.

Amount claimed: R186,500.00

Bongani Mthembu, policy POL-830304
Cell 082 555 0304   bongani.mthembu@example.com

--- SAPS case registration (copy) ---
Theft of motor vehicle reported at Exampleville SAPS on 12 September 2026 at 15:40. Complainant states the vehicle was last seen on 11 September 2026 at 21:00 and found missing at 05:50 on 12 September 2026.
""",
      [("immediately, if possible, but no later than 24 hours after the incident.", 15)],
      ("reported at Exampleville SAPS on 12 September 2026 at 15:40", "SAPS case registration"),
      {"plan_schedule": {"plan": "Discovery Insure Comprehensive Car Plan", "vehicle": "2021 Toyota Corolla Cross",
                         "registration": "ZZ 13 AA GP", "insured_value": 186500, "excess": 7000,
                         "pre_inspection": "certificate received 2025-11-04", "use": "private",
                         "regular_driver": "Bongani Mthembu"}},
      "Discovery asks for a report 'immediately, if possible, but no later than 24 hours'. The claimant had a reason for the afternoon visit and reported about 10 hours after discovery, inside the 24-hour outer limit.",
      src="OSTI-02", variant_of="k6-police-01-outp-10h", fact="wording: OUT-P -> DISC", must=["15:40|10 hours", "24 hours"]),
]

