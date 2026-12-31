from v3_common import C, COV, REV, NOT, sig

GROUP_SPLIT = {"speed": "dev", "hijack": "heldout", "portable": "dev", "regdriver": "dev", "premium": "heldout"}

MIWAY_Q = ("If I or anyone drives my vehicle and materially exceeds the speed limit that reduces the driver's own and other road users' ability to react and avoid loss.", 24)
BR_RECKLESS = ("You must not be reckless or deliberately cause any theft, loss or damage, bodily injury and accidents.", 8)
BR_REJECT = ("We have the right to reject your claim if you do not comply with this condition.", 8)


def miway_car(reg, value, desc="2019 Volkswagen Polo"):
    return {"coversheet": {"insured_items": [{"section": "Miwheels", "description": desc, "registration": reg,
                                              "insured_value": value, "excess": 6000, "use": "private",
                                              "regular_driver": "policyholder"}]}}


def bryte_car(reg, value, desc="2019 Volkswagen Polo"):
    return {"motor_vehicle": {"description": desc, "registration": reg, "maximum_amount_of_cover": value,
                              "cover": "Comprehensive", "excess": 6500, "use": "private"},
            "tracking_device": "not required"}


def outp_car(reg, value, driver, desc, excess=5000, basis="retail value"):
    return {"vehicle": {"description": desc, "registration": reg, "outsured_value": value, "value_basis": basis,
                        "excess": excess, "cover": "Comprehensive", "use": "private", "regular_driver": driver,
                        "anti_theft_devices_required": "none"}}


CLAIMS = [
    # ---------------------------------------------------------------- speed (NFO-14, NFO-15)
    C("k6-speed-01-miway-114-in-60", "speed", "MIWAY", "POL-830901", "Rudi van Wyk", "2026-10-03", 143000, "auto", NOT,
      "speed_exclusion",
      """Subject: Accident claim - POL-830901

Good day

On 3 October 2026 at about 23:10 I lost control of my car on a road in Exampleville and hit a tree. I was not hurt. The car was towed from the scene.

Vehicle: 2019 Volkswagen Polo, registration ZZ 60 FF GP. Amount claimed: R143,000.00 (repair quote).

Rudi van Wyk, policy POL-830901
Cell 082 555 0901   rudi.vanwyk@example.com

--- Telematics data extract (insurer's device report) ---
Event: impact detected 23:10:41. Speed 5 seconds before impact: 114 km/h. Posted speed limit for the road segment: 60 km/h. Road: dry, street-lit.
""",
      [MIWAY_Q],
      ("Speed 5 seconds before impact: 114 km/h", "telematics extract"),
      miway_car("ZZ 60 FF GP", 150000),
      "Miway excludes loss when the driver 'materially exceeds the speed limit'. Driving at 114 km/h in a 60 km/h zone is nearly double the limit and clearly material. No wording in the set has a km/h threshold, so this uses the 'materially' test; the ombud upheld a rejection at the same speeds (NFO-15) under a 20 km/h rule.",
      src="NFO-15", must=["114", "60", "materially"]),
    C("k6-speed-02-miway-64-in-60", "speed", "MIWAY", "POL-830902", "Annelie Botha", "2026-10-03", 143000, "auto", COV,
      "speed_exclusion",
      """Subject: Accident claim - POL-830902

Good day

On 3 October 2026 at about 23:10 I lost control of my car on a wet patch on a road in Exampleville and hit a tree. I was not hurt. The car was towed from the scene.

Vehicle: 2019 Volkswagen Polo, registration ZZ 61 FF GP. Amount claimed: R143,000.00 (repair quote).

Annelie Botha, policy POL-830902
Cell 082 555 0902   annelie.botha@example.com

--- Telematics data extract (insurer's device report) ---
Event: impact detected 23:10:41. Speed 5 seconds before impact: 64 km/h. Posted speed limit for the road segment: 60 km/h. Road: wet, street-lit.
""",
      [MIWAY_Q],
      ("Speed 5 seconds before impact: 64 km/h", "telematics extract"),
      miway_car("ZZ 61 FF GP", 150000),
      "Four km/h over the limit on a wet road is not 'materially' exceeding it. The word 'materially' is undefined, so a careful labeller might choose NEEDS REVIEW; I read a 7% excess as plainly not material. Payable is not set.",
      src="NFO-14", variant_of="k6-speed-01-miway-114-in-60", fact="speed: 114 -> 64 km/h in a 60 zone", must=["64", "60", "materially"]),
    C("k6-speed-03-bryte-114-in-60", "speed", "BRYTE", "POL-830903", "Marius Steyn", "2026-10-03", 143000, "auto", NOT,
      "speed_exclusion",
      """Subject: Accident claim - POL-830903

Good day

On 3 October 2026 at about 23:10 I lost control of my car on a road in Exampleville and hit a tree. I was not hurt. The car was towed from the scene.

Vehicle: 2019 Volkswagen Polo, registration ZZ 62 FF GP. Amount claimed: R143,000.00 (repair quote).

Marius Steyn, policy POL-830903
Cell 082 555 0903   marius.steyn@example.com

--- Telematics data extract ---
Event: impact detected 23:10:41. Speed 5 seconds before impact: 114 km/h. Posted speed limit for the road segment: 60 km/h. Road: dry, street-lit.
""",
      [BR_RECKLESS, BR_REJECT],
      ("Speed 5 seconds before impact: 114 km/h", "telematics extract"),
      bryte_car("ZZ 62 FF GP", 150000),
      "Bryte has no speed exclusion but forbids recklessness, with a right to reject. Driving at almost twice the limit on a dry urban road is reckless on any ordinary reading. The ombud applied a recklessness test in this kind of case (OSTI-04, NFO-14).",
      src="NFO-15", variant_of="k6-speed-01-miway-114-in-60", fact="wording: MIWAY (materially exceeds) -> BRYTE (reckless)", must=["114", "reckless"]),
    C("k6-speed-04-bryte-71-in-61", "speed", "BRYTE", "POL-830904", "Charne Joubert", "2026-10-03", 143000, "auto", COV,
      "speed_exclusion",
      """Subject: Accident claim - POL-830904

Good day

On 3 October 2026 at about 23:10 I lost control of my car on a bend in Exampleville and hit a tree. I was not hurt. The car was towed from the scene.

Vehicle: 2019 Volkswagen Polo, registration ZZ 63 FF GP. Amount claimed: R143,000.00 (repair quote).

Charne Joubert, policy POL-830904
Cell 082 555 0904   charne.joubert@example.com

--- Telematics data extract ---
Event: impact detected 23:10:41. Speed 5 seconds before impact: 71 km/h. Posted speed limit for the road segment: 61 km/h (bend). Road: dry, street-lit.
""",
      [BR_RECKLESS],
      ("Speed 5 seconds before impact: 71 km/h", "telematics extract"),
      bryte_car("ZZ 63 FF GP", 150000),
      "Ten km/h over on a bend is careless at most, not reckless, and Bryte has no speed limit rule. The ombud advised settlement on 61 to 71 km/h on a bend (NFO-14). A careful labeller could say NEEDS REVIEW.",
      src="NFO-14", variant_of="k6-speed-03-bryte-114-in-60", fact="speed: 114 in a 60 zone -> 71 in a 61 bend", must=["71", "reckless"]),

    # ---------------------------------------------------------------- hijack with engine running (NFO-08)
    C("k6-hijack-01-outp-engine-running", "hijack", "OUT-P", "POL-831001", "Bheki Ntuli", "2026-08-15", 212000, "auto", REV,
      "duty_of_care",
      """Subject: Hijacking claim - POL-831001

Good day

On 15 August 2026 at about 22:40 I was driving home from work on a quiet road outside Exampleville. I needed to relieve myself, so I stopped at the side of the road, left the engine running and the headlights on, and stepped about two metres from the car. Two armed men came out of the dark, took my keys and phone and drove off in the car. I reported it at Exampleville SAPS at 23:50 (CAS 405/08/2026) and phoned OUTsurance the same night.

Vehicle: 2022 Toyota Hilux, registration ZZ 70 GG GP. Amount claimed: R212,000.00 (insured value).

Bheki Ntuli, policy POL-831001
Cell 082 555 1001   bheki.ntuli@example.com

--- SAPS statement (extract) ---
Complainant states he stopped on the roadside to relieve himself, leaving the engine running, and was held at gunpoint by two men who took the vehicle. Complainant was not injured. Vehicle not recovered.
""",
      [("Take reasonable, necessary steps to prevent or minimise loss, damage, injury or liability.", 13)],
      ("leaving the engine running", "SAPS statement"),
      outp_car("ZZ 70 GG GP", 212000, "Bheki Ntuli", "2022 Toyota Hilux", excess=6000),
      "OUTsurance requires 'reasonable, necessary steps' to prevent loss. Whether stopping on a dark road with the engine running was unreasonable is a judgment on negligence. The ombud decided for the insured because the test applied was recklessness (NFO-08); OUTsurance's wording does not say recklessness. Needs review.",
      src="NFO-08", must=["engine running", "reasonable"]),
    C("k6-hijack-02-outp-at-gate", "hijack", "OUT-P", "POL-831002", "Cebo Ngema", "2026-08-15", 212000, "auto", COV,
      "duty_of_care",
      """Subject: Hijacking claim - POL-831002

Good day

On 15 August 2026 at about 22:40 I stopped at the gate of my home in Exampleville and waited for it to open. The engine was running, as I was still in the car and about to drive in. Two armed men pulled me out of the car and drove off in it. I reported it at Exampleville SAPS at 23:50 (CAS 406/08/2026) and phoned OUTsurance the same night.

Vehicle: 2022 Toyota Hilux, registration ZZ 71 GG GP. Amount claimed: R212,000.00 (insured value).

Cebo Ngema, policy POL-831002
Cell 082 555 1002   cebo.ngema@example.com

--- SAPS statement (extract) ---
Complainant states he was waiting in the vehicle at his home gate when two men with firearms removed him from the vehicle and drove off. Vehicle not recovered. Complainant uninjured.
""",
      [("report any lost items, fire, theft, hijack (including attempted theft or hijack) or damage caused intentionally to the police within 24 hours of the incident", 6),
       ("Take reasonable, necessary steps to prevent or minimise loss, damage, injury or liability.", 13)],
      ("waiting in the vehicle at his home gate", "SAPS statement"),
      outp_car("ZZ 71 GG GP", 212000, "Cebo Ngema", "2022 Toyota Hilux", excess=6000),
      "A hijacking at the owner's gate with the owner in the car shows no lapse in care and was reported to the police within 24 hours. Covered at the insured value less the R6,000 excess.",
      src="NFO-08", variant_of="k6-hijack-01-outp-engine-running", fact="circumstance: stopped at the roadside, got out and left the engine running -> waiting in the car at his own gate",
      payable=206000, must=["gate", "hijack"]),

    # ---------------------------------------------------------------- phones and portable items (NFO-27, 28, 29)
    C("k6-portable-01-outp-no-forced-entry", "portable", "OUT-P", "POL-831101", "Ruan Fourie", "2026-05-30", 6500, "portable", NOT,
      "vehicle_theft_conditions",
      """Subject: Cell phone theft claim - POL-831101

Good day

On 30 May 2026 I left my cell phone in the locked cubby hole of my car at the Exampleville Mall for about two hours. When I came back the car was still locked, but the phone was gone. There is no broken window or lock. The phone is noted on my schedule as a specified item. I reported it at SAPS (CAS 522/05/2026).

Amount claimed: R6,500.00 (replacement value of the phone).

Ruan Fourie, policy POL-831101
Cell 082 555 1101   ruan.fourie@example.com

--- Vehicle inspection note (garage) ---
Car inspected on 31 May 2026 after the theft report. Doors, windows and boot show no signs of forced entry. Central locking working. Cubby hole lid closed and undamaged.
""",
      [("Entry to such locked vehicle is accompanied by visible signs of forced entry and The property is concealed", 49)],
      ("show no signs of forced entry", "garage inspection note"),
      {"out_and_about": {"unspecified": {"overall_maximum": 3000, "maximum_per_item": 1500},
                         "specified_items": [{"item": "Samsung Galaxy cell phone", "outsured_value": 6500}],
                         "excess": 1000}},
      "The phone is specified, so cover applies, but theft from an unattended vehicle is covered only if the vehicle was entered with visible forced entry and the item was concealed. No forced entry, so not covered. Matches the ombud's rejection in NFO-29.",
      src="NFO-29", must=["forced entry", "cubby"]),
    C("k6-portable-02-outp-forced-entry", "portable", "OUT-P", "POL-831102", "Elsie Marais", "2026-05-30", 6500, "portable", COV,
      "vehicle_theft_conditions",
      """Subject: Cell phone theft claim - POL-831102

Good day

On 30 May 2026 I left my cell phone in the locked cubby hole of my car at the Exampleville Mall for about two hours. When I came back the rear passenger window had been smashed and the cubby hole had been forced open. The phone was gone. The phone is noted on my schedule as a specified item. I reported it at SAPS (CAS 523/05/2026).

Amount claimed: R6,500.00 (replacement value of the phone).

Elsie Marais, policy POL-831102
Cell 082 555 1102   elsie.marais@example.com

--- Vehicle inspection note (garage) ---
Car inspected on 31 May 2026 after the theft report. Rear left passenger window smashed from outside; glass inside the cabin. Cubby hole lid forced and the latch broken.
""",
      [("Entry to such locked vehicle is accompanied by visible signs of forced entry and The property is concealed", 49)],
      ("Rear left passenger window smashed from outside", "garage inspection note"),
      {"out_and_about": {"unspecified": {"overall_maximum": 3000, "maximum_per_item": 1500},
                         "specified_items": [{"item": "Samsung Galaxy cell phone", "outsured_value": 6500}],
                         "excess": 1000}},
      "Visible forced entry and a phone stored in a cubby hole (which the wording counts as concealed) meet both conditions. Payable is R6,500 less the R1,000 excess.",
      src="NFO-29", variant_of="k6-portable-01-outp-no-forced-entry", fact="evidence: no forced entry -> smashed window and forced cubby hole",
      payable=5500, must=["forced", "cubby|concealed"]),
    C("k6-portable-03-outp-phone-not-specified", "portable", "OUT-P", "POL-831103", "Shireen Abrahams", "2026-05-30", 6500, "portable", NOT,
      "specified_item_required",
      """Subject: Cell phone theft claim - POL-831103

Good day

On 30 May 2026 my cell phone was snatched out of my hand by a man on a bicycle outside the Exampleville Mall. I reported it at SAPS (CAS 524/05/2026). I bought the phone three weeks ago to replace my old one. I have Out-and-About cover on my policy.

Amount claimed: R6,500.00 (replacement value of the phone).

Shireen Abrahams, policy POL-831103
Cell 082 555 1103   shireen.abrahams@example.com

--- SAPS case registration (copy) ---
Robbery (snatching) of a cell phone reported on 30 May 2026. Complainant states the phone was a new device purchased on 9 May 2026.
""",
      [("Cell phones and electronic items are only covered if they are noted under specified", 49)],
      ("a new device purchased on 9 May 2026", "SAPS case registration"),
      {"out_and_about": {"unspecified": {"overall_maximum": 3000, "maximum_per_item": 1500},
                         "specified_items": [{"item": "Samsung Galaxy cell phone (previous device, serial ending 4471)", "outsured_value": 4000}],
                         "excess": 1000}},
      "OUTsurance covers cell phones only when they are specified on the schedule. The schedule lists the old phone, not the new one, and the unspecified cover does not extend to phones. Matches NFO-28 (replacement phone not added).",
      src="NFO-28", variant_of="k6-portable-01-outp-no-forced-entry", fact="item: specified phone stolen from locked car -> new phone not specified, snatched in the street",
      must=["specified", "new"]),
    C("k6-portable-04-kp-imei-matches", "portable", "KP", "POL-831104", "Wandile Mbatha", "2026-05-30", 8900, "portable", COV,
      "specified_item_required",
      """Subject: Cell phone claim - POL-831104

Good day

On 30 May 2026 at a traffic light in Exampleville a man reached through my open car window and took my cell phone from the passenger seat. I reported it at SAPS (CAS 525/05/2026). I blacklisted the phone with my network provider the same hour. The phone is the one on my policy schedule.

Amount claimed: R8,900.00 (replacement value on the schedule).

Wandile Mbatha, policy POL-831104
Cell 082 555 1104   wandile.mbatha@example.com

--- Blacklist confirmation and SAPS case number ---
Network provider: device with IMEI 000000000000001 blacklisted on 30 May 2026, reference BL-4471-26. SAPS case CAS 525/05/2026 (robbery, snatching through an open window).
""",
      [("The IMEI number of the phone that you're claiming for matches that IMEI number that's noted on your policy schedule.", 113),
       ("You're only covered for portable possessions if the items are noted on your policy schedule and you pay an additional monthly premium for them.", 110)],
      ("device with IMEI 000000000000001 blacklisted", "blacklist confirmation"),
      {"portable_possessions": {"items": [{"item": "cell phone", "imei": "000000000000001", "replacement_value": 8900,
                                           "specified": True, "monthly_premium_paid": True}],
                                "excess": 900,
                                "phone_in_use_since_inception": "calls and SMS recorded on this IMEI after inception"}},
      "The phone's IMEI matches the schedule, it is a specified item with premium paid, and the claimant blacklisted it and reported to the police. Payable is R8,900 less the R900 excess.",
      src="NFO-27", payable=8000, must=["IMEI", "blacklist"]),
    C("k6-portable-05-kp-imei-mismatch", "portable", "KP", "POL-831105", "Fatima Cassim", "2026-05-30", 8900, "portable", NOT,
      "specified_item_required",
      """Subject: Cell phone claim - POL-831105

Good day

On 30 May 2026 at a traffic light in Exampleville a man reached through my open car window and took my cell phone from the passenger seat. I reported it at SAPS (CAS 526/05/2026) and blacklisted the phone. I upgraded to this phone in April and have not yet told King Price about the new phone.

Amount claimed: R8,900.00

Fatima Cassim, policy POL-831105
Cell 082 555 1105   fatima.cassim@example.com

--- Blacklist confirmation and SAPS case number ---
Network provider: device with IMEI 000000000000002 blacklisted on 30 May 2026, reference BL-4472-26. SAPS case CAS 526/05/2026 (robbery, snatching through an open window).
""",
      [("The IMEI number of the phone that you're claiming for matches that IMEI number that's noted on your policy schedule.", 113)],
      ("device with IMEI 000000000000002 blacklisted", "blacklist confirmation"),
      {"portable_possessions": {"items": [{"item": "cell phone", "imei": "000000000000001", "replacement_value": 8900,
                                           "specified": True, "monthly_premium_paid": True}],
                                "excess": 900}},
      "The stolen phone's IMEI is not the one on the schedule. King Price pays only if the claimed phone's IMEI matches. Matches the ombud's rejection in NFO-28.",
      src="NFO-28", variant_of="k6-portable-04-kp-imei-matches", fact="IMEI on the stolen phone: matches the schedule -> a newer phone not on the schedule",
      must=["IMEI", "schedule"]),

    # ---------------------------------------------------------------- regular driver (OSTI-17)
    C("k6-regdriver-01-outp-daughter-drives", "regdriver", "OUT-P", "POL-831201", "Gerhard Kruger", "2026-06-18", 54200, "auto", NOT,
      "regular_driver",
      """Subject: Accident claim - POL-831201

Good day

On 18 June 2026 my daughter (19) was driving my car to university when she hit the back of another car in Exampleville. Our car was damaged. I am noted as the regular driver on the policy. Since she started at university in February she has driven the car to campus every day, and I take a taxi to work. I did not tell OUTsurance.

Vehicle: 2018 Renault Kwid, registration ZZ 80 HH GP. Amount claimed: R54,200.00.

Gerhard Kruger, policy POL-831201
Cell 082 555 1201   gerhard.kruger@example.com

--- Claimant's driving statement ---
Since February 2026 my daughter has driven the car on every weekday to campus. I use it only on some weekends. She is the person who drives the car most often.
""",
      [("We would therefore be receiving the incorrect premium and it would mean that your vehicle is not covered.", 12),
       ("The regular driver is the person who drives the vehicle most often in any monthly period and is noted on your schedule.", 12)],
      ("She is the person who drives the car most often", "claimant's driving statement"),
      outp_car("ZZ 80 HH GP", 98000, "Gerhard Kruger", "2018 Renault Kwid", excess=4000, basis="market value"),
      "The schedule names the father as regular driver, but the daughter has driven most often for four months and he did not tell the insurer. OUTsurance's own example says an unreported change of regular driver 'would mean that your vehicle is not covered'. The ombud settled proportionately instead (OSTI-17, partial); a careful labeller could choose NEEDS REVIEW.",
      src="OSTI-17", must=["regular driver", "daughter"]),
    C("k6-regdriver-02-outp-occasional", "regdriver", "OUT-P", "POL-831202", "Hendrik Smit", "2026-06-18", 54200, "auto", COV,
      "regular_driver",
      """Subject: Accident claim - POL-831202

Good day

On 18 June 2026 my daughter (19) was driving my car to university when she hit the back of another car in Exampleville. Our car was damaged. I am noted as the regular driver on the policy. She borrows the car about once a week; I drive it every day to work.

Vehicle: 2018 Renault Kwid, registration ZZ 81 HH GP. Amount claimed: R54,200.00.

Hendrik Smit, policy POL-831202
Cell 082 555 1202   hendrik.smit@example.com

--- Claimant's driving statement ---
I drive the car every weekday to work. My daughter borrows it on Thursdays when she has a late lecture. I am the person who drives the car most often.
""",
      [("The regular driver is the person who drives the vehicle most often in any monthly period and is noted on your schedule.", 12),
       ("Anyone driving the vehicle must adhere to the terms and conditions of this policy.", 14)],
      ("I am the person who drives the car most often", "claimant's driving statement"),
      outp_car("ZZ 81 HH GP", 98000, "Hendrik Smit", "2018 Renault Kwid", excess=4000, basis="market value"),
      "The regular driver is whoever drives most often. The father still does, so the schedule is correct and an occasional driver does not need to be reported. Payable is R54,200 less the R4,000 excess.",
      src="OSTI-17", variant_of="k6-regdriver-01-outp-daughter-drives", fact="who drives most: the daughter every weekday -> the father, daughter once a week",
      payable=50200, must=["regular driver", "most often"]),

    # ---------------------------------------------------------------- unpaid premium (NFO-21)
    C("k6-premium-01-outp-unpaid", "premium", "OUT-P", "POL-831301", "Tumelo Sekhukhune", "2026-03-20", 61800, "auto", NOT,
      "premium_lapse",
      """Subject: Accident claim - POL-831301

Good day

On 20 March 2026 another driver reversed into my parked car in Exampleville. Please register a claim for the repairs. I know my March debit order bounced because my salary was late, but I am a long-standing client.

Vehicle: 2019 Mazda 2, registration ZZ 90 JJ GP. Amount claimed: R61,800.00.

Tumelo Sekhukhune, policy POL-831301
Cell 082 555 1301   tumelo.sekhukhune@example.com

--- OUTsurance premium statement (attached) ---
Premium due 1 March 2026: debit order returned unpaid (insufficient funds). Second automatic deduction on 16 March 2026: returned unpaid. Premium for March 2026 outstanding at 20 March 2026.
""",
      [("If this premium is also not paid you will have no cover for the period for which you did not pay.", 3)],
      ("Second automatic deduction on 16 March 2026: returned unpaid", "premium statement"),
      {**outp_car("ZZ 90 JJ GP", 118000, "Tumelo Sekhukhune", "2019 Mazda 2", excess=4500, basis="market value"),
       "premium": {"payment_method": "monthly debit order", "debit_order_date": "1st of each month", "policy_inception": "2025-02-01"}},
      "The March premium was not paid on the due date or at the second deduction after 15 days, and the wording says there is then no cover for the period not paid. The loss on 20 March falls in that period. Matches NFO-21.",
      src="NFO-21", must=["premium", "March"]),
    C("k6-premium-02-outp-grace-then-paid", "premium", "OUT-P", "POL-831302", "Karabo Moeketsi", "2026-03-10", 61800, "auto", COV,
      "premium_lapse",
      """Subject: Accident claim - POL-831302

Good day

On 10 March 2026 another driver reversed into my parked car in Exampleville. Please register a claim for the repairs. My March debit order bounced on 1 March because my salary was late; the automatic second deduction went through on 16 March.

Vehicle: 2019 Mazda 2, registration ZZ 91 JJ GP. Amount claimed: R61,800.00.

Karabo Moeketsi, policy POL-831302
Cell 082 555 1302   karabo.moeketsi@example.com

--- OUTsurance premium statement (attached) ---
Premium due 1 March 2026: debit order returned unpaid. Second automatic deduction on 16 March 2026: successful, premium for March 2026 received in full.
""",
      [("If the premium is not paid on the payment date, you have a 15 day grace period after which we will automatically deduct the premium from the same account to ensure continuous cover.", 3)],
      ("Second automatic deduction on 16 March 2026: successful", "premium statement"),
      {**outp_car("ZZ 91 JJ GP", 118000, "Karabo Moeketsi", "2019 Mazda 2", excess=4500, basis="market value"),
       "premium": {"payment_method": "monthly debit order", "debit_order_date": "1st of each month", "policy_inception": "2025-02-01"}},
      "The loss fell inside the 15-day grace period and the second deduction succeeded, so cover continued. Payable is R61,800 less the R4,500 excess.",
      src="NFO-21", variant_of="k6-premium-01-outp-unpaid", fact="second deduction: returned unpaid -> successful (loss on 10 March, inside the grace period)",
      payable=57300, must=["grace", "16 March"]),
]
