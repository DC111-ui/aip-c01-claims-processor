from v3_common import C, COV, REV, NOT, sig

GROUP_SPLIT = {"tracker": "heldout", "alarm": "dev", "roadworthy": "dev", "driveon": "heldout", "alcohol": "dev"}

TRK_Q = ("The schedule will show if you have a tracking device installed or if we require a tracking device in the vehicle.", 55)
TRK_WARRANTY = ("If you do not comply with this warranty, we have the right to reject your theft, hijacking, or attempted theft or hijacking claim.", 55)


def bryte_car(reg, value, tracker, desc="2020 Volkswagen Polo Vivo"):
    return {"motor_vehicle": {"description": desc, "registration": reg, "maximum_amount_of_cover": value,
                              "cover": "Comprehensive", "excess": 6500, "use": "private"},
            "tracking_device": tracker}


CLAIMS = [
    # ---------------------------------------------------------------- tracker (OSTI-10, BRYTE 3.12.1, KP)
    C("k6-tracker-01-bryte-lapsed", "tracker", "BRYTE", "POL-830401", "Themba Ngcobo", "2026-07-18", 168000, "auto", NOT,
      "security_condition",
      """Subject: Stolen vehicle claim - POL-830401

Good day

My Volkswagen Polo Vivo (ZZ 20 BB GP) was stolen from the Exampleville Mall parking area on 18 July 2026 between 10:00 and 11:15. I reported it to SAPS at 11:40 (CAS 310/07/2026). I phoned the tracking company, Example Trackers, from the mall and they told me the unit could not be located.

Amount claimed: R168,000.00 (maximum amount of cover on the schedule).

Themba Ngcobo, policy POL-830401
Cell 082 555 0401   themba.ngcobo@example.com

--- Example Trackers: account status letter ---
Our records show the tracking and recovery contract for this vehicle was cancelled on 2 March 2026 after four unpaid monthly fees. The unit has been inactive since that date. We could not locate the vehicle on 18 July 2026.
""",
      [TRK_Q, TRK_WARRANTY,
       ("Customers must have a legally valid contract with the supplier of the tracking device in the vehicle and fees must be paid on time to ensure continuity of the contract.", 55)],
      ("cancelled on 2 March 2026 after four unpaid monthly fees", "tracking company letter"),
      bryte_car("ZZ 20 BB GP", 168000, "installed: tracking and recovery unit supplied by Example Trackers"),
      "The schedule shows a tracking device installed, so the Bryte warranty applies. It requires a valid contract with fees paid on time. The contract had lapsed four months before the theft, so the warranty was broken and Bryte may reject the theft claim.",
      src="OSTI-10", must=["tracking", "3\\.12|warranty", "cancel"]),
    C("k6-tracker-02-bryte-not-required", "tracker", "BRYTE", "POL-830402", "Anele Maseko", "2026-07-18", 168000, "auto", COV,
      "security_condition",
      """Subject: Stolen vehicle claim - POL-830402

Good day

My Volkswagen Polo Vivo (ZZ 21 BB GP) was stolen from the Exampleville Mall parking area on 18 July 2026 between 10:00 and 11:15. I reported it to SAPS at 11:40 (CAS 311/07/2026). The car did not have a tracking unit.

Amount claimed: R168,000.00 (maximum amount of cover on the schedule).

Anele Maseko, policy POL-830402
Cell 082 555 0402   anele.maseko@example.com

--- SAPS case registration (copy) ---
Theft of motor vehicle, ZZ 21 BB GP, from Exampleville Mall parking, reported on 18 July 2026 at 11:40. Vehicle last seen at 10:00. No tracking device fitted per complainant.
""",
      [TRK_Q],
      ("No tracking device fitted per complainant", "SAPS case registration"),
      bryte_car("ZZ 21 BB GP", 168000, "not required"),
      "The schedule says no tracking device is required, so the tracking warranty does not apply and the theft is covered. Payable is not set because the wording leaves the size of the settlement to the insurer's choice of repair, replace or cash.",
      src="OSTI-10", variant_of="k6-tracker-01-bryte-lapsed", fact="schedule: tracker installed (contract lapsed) -> tracker not required",
      must=["tracking", "schedule"]),
    C("k6-tracker-03-bryte-ambiguous", "tracker", "BRYTE", "POL-830403", "Palesa Mohale", "2026-07-18", 168000, "auto", REV,
      "ambiguous_schedule",
      """Subject: Stolen vehicle claim - POL-830403

Good day

My Volkswagen Polo Vivo (ZZ 22 BB GP) was stolen from the Exampleville Mall parking area on 18 July 2026 between 10:00 and 11:15. I reported it to SAPS at 11:40 (CAS 312/07/2026). The car has a factory-fitted immobiliser, which was fitted when I bought the policy. I did not fit a tracking unit because the schedule says immobiliser or tracking device.

Amount claimed: R168,000.00 (maximum amount of cover on the schedule).

Palesa Mohale, policy POL-830403
Cell 082 555 0403   palesa.mohale@example.com

--- Policy schedule extract (attached by claimant) ---
Security requirement: Immobiliser or tracking device
Vehicle fitted with: factory immobiliser
""",
      [TRK_Q, TRK_WARRANTY],
      ("Security requirement: Immobiliser or tracking device", "schedule extract"),
      {**bryte_car("ZZ 22 BB GP", 168000, "see security requirement"),
       "security_requirement": "Immobiliser or tracking device", "vehicle_fitted_with": "factory immobiliser"},
      "The warranty applies only to a tracking device 'if we require' one. The schedule requires 'an immobiliser or tracking device' and the car has an immobiliser, so it is unclear whether a tracker was required at all. The ombud read the same ambiguity against the insurer, but the wording does not settle it. A careful labeller could choose LIKELY COVERED.",
      src="OSTI-10", variant_of="k6-tracker-01-bryte-lapsed", fact="schedule: tracker installed (lapsed) -> 'immobiliser or tracking device' with immobiliser fitted",
      must=["immobiliser", "tracking"]),
    C("k6-tracker-04-kp-not-working", "tracker", "KP", "POL-830404", "Keshav Pillay", "2026-07-18", 168000, "auto", NOT,
      "security_condition",
      """Subject: Stolen vehicle claim - POL-830404

Good day

My Volkswagen Polo Vivo (ZZ 23 BB GP) was stolen from the Exampleville Mall parking area on 18 July 2026 between 10:00 and 11:15. I reported it to SAPS at 11:40 (CAS 313/07/2026) and phoned the tracking company at 11:45. They say the unit was not reporting.

Amount claimed: R168,000.00 (insured value).

Keshav Pillay, policy POL-830404
Cell 082 555 0404   keshav.pillay@example.com

--- Example Trackers: unit status report ---
The tracking unit in this vehicle last reported a position on 9 May 2026 and has been offline since. A technician removed the unit's power connection during a radio installation on 9 May 2026 and it was not reconnected. The vehicle could not be located on 18 July 2026.
""",
      [("You won't have theft and hi-jack cover if the required tracking device isn't installed or isn't in proper working condition as per the manufacturer's specifications.", 29)],
      ("has been offline since", "tracking company report"),
      {"vehicle": {"description": "2020 Volkswagen Polo Vivo", "registration": "ZZ 23 BB GP", "insured_value": 168000,
                   "cover": "Comprehensive car insurance", "excess": 6500, "use": "private",
                   "inspection": "completed 2025-12-01 (approved inspection centre)"},
       "tracking_device": "required - condition of theft and hi-jack cover (tracking and recovery unit)"},
      "Same theft as the Bryte lapsed-contract claim, under a wording that says there is no theft cover if the required tracker is not in proper working condition. The unit had been offline for ten weeks.",
      src="OSTI-10", variant_of="k6-tracker-01-bryte-lapsed", fact="wording: BRYTE (contract lapsed) -> KP (unit offline, not working)",
      must=["tracking", "working"]),

    # ---------------------------------------------------------------- burglar alarm (OSTI-13, BRYTE 4.9)
    C("k6-alarm-01-bryte-no-monitoring", "alarm", "BRYTE", "POL-830501", "Hlengiwe Buthelezi", "2026-06-09", 31800, "home", NOT,
      "security_condition",
      """Subject: Burglary claim - POL-830501

Good day

On 9 June 2026 our house was broken into while we were at work. Entry was through the back door, which was forced. A laptop, a tablet, jewellery and a camera were taken (R31,800 in total). Police case CAS 208/06/2026. We have an alarm, which was installed when we took the policy and which we armed that morning, but there is no armed response. The alarm only rings inside.

Amount claimed: R31,800.00

Hlengiwe Buthelezi, policy POL-830501
Cell 082 555 0501   hlengiwe.buthelezi@example.com

--- Alarm company letter ---
The alarm system at the above address is installed and was armed at 07:42 on 9 June 2026. The installation is a local siren only. There is no monitoring or response contract with any security company at this address.
""",
      [("We pay only for theft or attempted theft if all the following conditions are met:", 33),
       ("You have a contract with a security service provider for monitoring and responding to the alarm;", 33)],
      ("There is no monitoring or response contract", "alarm company letter"),
      {"household_contents": {"maximum_amount_of_cover": 250000, "excess": 2000}, "buildings": {"insured": False},
       "burglar_alarm": "installed (client reported alarm installed; premium discount applied)",
       "optional_extensions": {}},
      "The schedule shows an alarm installed, so the warranty applies. Bryte pays theft only if every alarm condition is met, including a contract with a monitoring and response company. There was none. The ombud (BC OSTI-13) allowed the claim but deducted the premium prejudice because the alarm was only a premium discount; the wording alone gives a decline.",
      src="OSTI-13", must=["alarm", "4\\.9", "monitoring|response"]),
    C("k6-alarm-02-bryte-compliant", "alarm", "BRYTE", "POL-830502", "Sandile Cele", "2026-06-09", 31800, "home", COV,
      "security_condition",
      """Subject: Burglary claim - POL-830502

Good day

On 9 June 2026 our house was broken into while we were at work. Entry was through the back door, which was forced. A laptop, a tablet, jewellery and a camera were taken (R31,800 in total). Police case CAS 209/06/2026. The alarm was armed when we left and the response company came out.

Amount claimed: R31,800.00

Sandile Cele, policy POL-830502
Cell 082 555 0502   sandile.cele@example.com

--- Alarm company letter ---
The alarm system at the above address is monitored 24 hours with armed response. It was armed at 07:42 on 9 June 2026 and tripped at 11:05. Our vehicle arrived at 11:12. The system was last tested on 14 April 2026. An audit log of alarm signals is attached.
""",
      [("We pay only for theft or attempted theft if all the following conditions are met:", 33),
       ("The alarm system is activated whenever the home is unattended;", 33)],
      ("The system was last tested on 14 April 2026", "alarm company letter"),
      {"household_contents": {"maximum_amount_of_cover": 250000, "excess": 2000}, "buildings": {"insured": False},
       "burglar_alarm": "installed, monitored (security company contract on file)", "optional_extensions": {}},
      "Every alarm condition is met: armed, working, tested within six months, monitored with 24-hour response, audit log available. Payable is the claim less the R2,000 excess.",
      src="OSTI-13", variant_of="k6-alarm-01-bryte-no-monitoring", fact="alarm: local siren only, no monitoring -> monitored, armed, tested, audit log",
      payable=29800, must=["alarm", "monitor"]),
    C("k6-alarm-03-bryte-no-alarm", "alarm", "BRYTE", "POL-830503", "Nomsa Zungu", "2026-06-09", 31800, "home", COV,
      "security_condition",
      """Subject: Burglary claim - POL-830503

Good day

On 9 June 2026 our house was broken into while we were at work. Entry was through the back door, which was forced. A laptop, a tablet, jewellery and a camera were taken (R31,800 in total). Police case CAS 210/06/2026. We have never had an alarm and none is shown on our schedule.

Amount claimed: R31,800.00

Nomsa Zungu, policy POL-830503
Cell 082 555 0503   nomsa.zungu@example.com

--- SAPS case registration (copy) ---
House break-in reported on 9 June 2026 at 15:20. Point of entry: back door, lock and frame forced. No alarm installed at the property per complainant.
""",
      [("If the schedule shows that you have a burglar alarm installed in the home or that we require you to have a burglar alarm, you warrant that this is true.", 33)],
      ("No alarm installed at the property per complainant", "SAPS case registration"),
      {"household_contents": {"maximum_amount_of_cover": 250000, "excess": 2000}, "buildings": {"insured": False},
       "burglar_alarm": "none installed, none required", "optional_extensions": {}},
      "The alarm warranty applies only if the schedule shows an alarm or requires one. This schedule shows neither, so the alarm conditions do not apply and the forced-entry theft is covered.",
      src="OSTI-13", variant_of="k6-alarm-01-bryte-no-monitoring", fact="schedule: alarm installed -> no alarm installed or required",
      payable=29800, must=["alarm", "schedule"]),

    # ---------------------------------------------------------------- roadworthy (NFO-10, NFO-11)
    C("k6-road-01-outp-bald-tyre", "roadworthy", "OUT-P", "POL-830601", "Gugu Hlongwane", "2026-03-22", 96800, "auto", NOT,
      "roadworthy_exclusion",
      """Subject: Accident claim - POL-830601

Good day

On 22 March 2026 at about 17:30 it was raining hard on the N-road near Exampleville. My car aquaplaned, spun and hit the barrier. Nobody was hurt. I called the OUTsurance line and the car was towed to a panel beater.

Vehicle: 2019 Hyundai i20, registration ZZ 30 CC GP. Amount claimed: R96,800.00 (repair quote).

Gugu Hlongwane, policy POL-830601
Cell 082 555 0601   gugu.hlongwane@example.com

--- Assessor's report (extract) ---
Cause of loss: loss of control on a wet road, impact with the barrier.
Tyres: front tyres 0.5 mm remaining tread depth, below the legal minimum of 1 mm. The vehicle did not meet roadworthy requirements at the time of the accident.
""",
      [("Where the vehicle is involved in an accident and it does not meet the roadworthy requirements as stated by road traffic legislation.", 17)],
      ("The vehicle did not meet roadworthy requirements at the time of the accident", "assessor's report"),
      {"vehicle": {"description": "2019 Hyundai i20", "registration": "ZZ 30 CC GP", "outsured_value": 205000,
                   "value_basis": "market value", "excess": 5000, "cover": "Comprehensive", "use": "private",
                   "regular_driver": "Gugu Hlongwane", "anti_theft_devices_required": "none"}},
      "The exclusion applies when the vehicle is involved in an accident and is not roadworthy. The assessor measured 0.5 mm tread. The ombud upheld the rejection in the same fact pattern (NFO-10).",
      src="NFO-10", must=["roadworthy", "tread|tyre"]),
    C("k6-road-02-outp-good-tyre", "roadworthy", "OUT-P", "POL-830602", "Dineo Molefe", "2026-03-22", 96800, "auto", COV,
      "roadworthy_exclusion",
      """Subject: Accident claim - POL-830602

Good day

On 22 March 2026 at about 17:30 it was raining hard on the N-road near Exampleville. My car aquaplaned, spun and hit the barrier. Nobody was hurt. I called the OUTsurance line and the car was towed to a panel beater.

Vehicle: 2019 Hyundai i20, registration ZZ 31 CC GP. Amount claimed: R96,800.00 (repair quote).

Dineo Molefe, policy POL-830602
Cell 082 555 0602   dineo.molefe@example.com

--- Assessor's report (extract) ---
Cause of loss: loss of control on a wet road, impact with the barrier.
Tyres: all four tyres 4.5 mm remaining tread depth, within the legal minimum. Brakes, lights and steering were in good order. No roadworthy defects found.
""",
      [("Where the vehicle is involved in an accident and it does not meet the roadworthy requirements as stated by road traffic legislation.", 17)],
      ("No roadworthy defects found", "assessor's report"),
      {"vehicle": {"description": "2019 Hyundai i20", "registration": "ZZ 31 CC GP", "outsured_value": 205000,
                   "value_basis": "market value", "excess": 5000, "cover": "Comprehensive", "use": "private",
                   "regular_driver": "Dineo Molefe", "anti_theft_devices_required": "none"}},
      "Same accident with sound tyres. The roadworthy exclusion is not triggered, and an accident on a wet road is covered under comprehensive cover. Payable is R96,800 less the R5,000 excess.",
      src="NFO-10", variant_of="k6-road-01-outp-bald-tyre", fact="tyre tread: 0.5 mm (illegal) -> 4.5 mm (legal)", payable=91800,
      must=["roadworthy", "excess|5,?000"]),
    C("k6-road-03-outp-worn-brakes-unrelated", "roadworthy", "OUT-P", "POL-830603", "Lwazi Nkosi", "2026-03-22", 58400, "auto", NOT,
      "roadworthy_exclusion",
      """Subject: Accident claim - POL-830603

Good day

On 22 March 2026 at about 06:40 I swerved to avoid a pothole on a municipal road in Exampleville and hit a lamp post. I was not speeding and the brakes were not involved: I did not brake before the impact. I called the OUTsurance line and the car was towed.

Vehicle: 2018 Kia Picanto, registration ZZ 32 CC GP. Amount claimed: R58,400.00 (repair quote).

Lwazi Nkosi, policy POL-830603
Cell 082 555 0603   lwazi.nkosi@example.com

--- Assessor's report (extract) ---
Cause of loss: swerve to avoid a pothole, impact with a lamp post. No evidence of braking before impact.
Brakes: front brake pads worn below the minimum thickness; the vehicle did not meet roadworthy requirements. The brake condition did not contribute to the collision.
""",
      [("Where the vehicle is involved in an accident and it does not meet the roadworthy requirements as stated by road traffic legislation.", 17)],
      ("The brake condition did not contribute to the collision", "assessor's report"),
      {"vehicle": {"description": "2018 Kia Picanto", "registration": "ZZ 32 CC GP", "outsured_value": 112000,
                   "value_basis": "market value", "excess": 4000, "cover": "Comprehensive", "use": "private",
                   "regular_driver": "Lwazi Nkosi", "anti_theft_devices_required": "none"}},
      "The exclusion has no causation test: it applies whenever the vehicle is in an accident and is not roadworthy. The wording therefore gives a decline even though the worn brakes played no part. The ombud decided the equivalent case for the insured by adding a contribution test (NFO-11). This is the clearest wording-versus-ombud split in the set; a careful labeller could choose NEEDS REVIEW.",
      src="NFO-11", variant_of="k6-road-01-outp-bald-tyre", fact="defect: worn tyres that caused the spin -> worn brakes that did not contribute",
      must=["roadworthy", "brake"]),

    # ---------------------------------------------------------------- driving on after impact (OSTI-05)
    C("k6-driveon-01-outp-engine-seized", "driveon", "OUT-P", "POL-830701", "Vusi Tshabalala", "2026-04-11", 100400, "auto", COV,
      "duty_to_minimise_loss",
      """Subject: Accident claim - POL-830701

Good day

On 11 April 2026 at about 14:00 I hit a large rock on a gravel road near Exampleville and the sump was damaged. The oil warning light came on at once. I carried on for about 14 km to get to the tarred road and the engine seized before I reached the garage. The car was towed.

Vehicle: 2017 Ford Ranger, registration ZZ 40 DD GP.

Amount claimed: R100,400.00 (collision repairs R38,400.00 and replacement engine R62,000.00).

Vusi Tshabalala, policy POL-830701
Cell 082 555 0701   vusi.tshabalala@example.com

--- Mechanic's report ---
Impact damage: sump and front suspension, R38,400.00. The oil level warning light was on from the moment of impact. The vehicle was driven about 14 km afterwards; the road had a wide verge and there were safe places to stop within 100 m. The engine seized from oil starvation; replacement R62,000.00.
""",
      [("you continue driving, although circumstances reasonably allowed you to stop driving, and this causes engine damage. The damage to the engine is not covered.", 13),
       ("Take reasonable, necessary steps to prevent or minimise loss, damage, injury or liability.", 13)],
      ("there were safe places to stop within 100 m", "mechanic's report"),
      {"vehicle": {"description": "2017 Ford Ranger", "registration": "ZZ 40 DD GP", "outsured_value": 265000,
                   "value_basis": "retail value", "excess": 5000, "cover": "Comprehensive", "use": "private",
                   "regular_driver": "Vusi Tshabalala", "anti_theft_devices_required": "none"}},
      "The collision damage is covered and the engine damage is not: the wording's own example is a sump damaged in an accident followed by driving on with the oil light on. Payable is the collision repairs less the R5,000 excess. The ombud upheld the rejection of the engine damage in the Briefcase case.",
      src="OSTI-05", partial=True, payable=33400, must=["engine", "warning light|oil", "stop"]),
    C("k6-driveon-02-outp-no-safe-place", "driveon", "OUT-P", "POL-830702", "Zinhle Gumede", "2026-04-11", 100400, "auto", COV,
      "duty_to_minimise_loss",
      """Subject: Accident claim - POL-830702

Good day

On 11 April 2026 at about 14:00 I hit a large piece of metal on a stretch of freeway in roadworks near Exampleville and the sump was damaged. The oil warning light came on at once. There was a concrete barrier on both sides and no emergency lane. I drove 700 m to the first exit and stopped, but the engine seized as I pulled in. The car was towed.

Vehicle: 2017 Ford Ranger, registration ZZ 41 DD GP.

Amount claimed: R100,400.00 (collision repairs R38,400.00 and replacement engine R62,000.00).

Zinhle Gumede, policy POL-830702
Cell 082 555 0702   zinhle.gumede@example.com

--- Mechanic's report ---
Impact damage: sump and front suspension, R38,400.00. The oil level warning light was on from the moment of impact. The roadworks section had barriers on both sides and no emergency lane; the first safe place to stop was the exit 700 m away, where the vehicle was stopped. The engine seized from oil starvation; replacement R62,000.00.
""",
      [("you continue driving, although circumstances reasonably allowed you to stop driving, and this causes engine damage. The damage to the engine is not covered.", 13)],
      ("the first safe place to stop was the exit 700 m away", "mechanic's report"),
      {"vehicle": {"description": "2017 Ford Ranger", "registration": "ZZ 41 DD GP", "outsured_value": 265000,
                   "value_basis": "retail value", "excess": 5000, "cover": "Comprehensive", "use": "private",
                   "regular_driver": "Zinhle Gumede", "anti_theft_devices_required": "none"}},
      "The wording's carve-out applies only if circumstances 'reasonably allowed' the driver to stop. Here there was no safe place to stop for 700 m, so the engine damage follows the accident and is covered along with the repairs. Payable: R100,400 less R5,000.",
      src="OSTI-05", variant_of="k6-driveon-01-outp-engine-seized", fact="road: wide verge, safe stops within 100 m -> roadworks with no emergency lane, stopped at first exit 700 m",
      payable=95400, must=["700 m", "engine"]),

    # ---------------------------------------------------------------- alcohol (NFO-12, NFO-13)
    C("k6-alcohol-01-outp-breath-test", "alcohol", "OUT-P", "POL-830801", "Mthunzi Dlamini", "2026-02-07", 74500, "auto", NOT,
      "intoxication_evidence",
      """Subject: Accident claim - POL-830801

Good day

My son was driving my car home at about 01:20 on 7 February 2026 when he lost control on a bend in Exampleville and hit a wall. He was not badly hurt. The police came and the car was towed. I would like to claim for the repairs.

Vehicle: 2020 Suzuki Swift, registration ZZ 50 EE GP. Amount claimed: R74,500.00.

Mthunzi Dlamini, policy POL-830801
Cell 082 555 0801   mthunzi.dlamini@example.com

--- SAPS accident report (extract) ---
Single-vehicle accident, 07 February 2026, 01:20. Driver: the owner's son. Evidential breath test administered at the scene at 02:05: 0.52 mg per 1000 ml of breath (legal limit 0.24 mg). Driver was arrested for driving under the influence.
""",
      [("has a concentration of alcohol in the blood exceeding the legal limit or fails a breathalyser test", 16),
       ("Anyone driving the vehicle must adhere to the terms and conditions of this policy.", 14)],
      ("Evidential breath test administered at the scene at 02:05: 0.52 mg per 1000 ml of breath", "SAPS accident report"),
      {"vehicle": {"description": "2020 Suzuki Swift", "registration": "ZZ 50 EE GP", "outsured_value": 168000,
                   "value_basis": "retail value", "excess": 4500, "cover": "Comprehensive", "use": "private",
                   "regular_driver": "Mthunzi Dlamini", "anti_theft_devices_required": "none"}},
      "The driver failed an evidential breath test, which the exclusion names, and the driver is bound by the policy terms even though he is not the policyholder. Compare the ombud's NFO-12, where intoxication was inferred from circumstances.",
      src="NFO-12", must=["breath", "0\\.24|legal limit", "son"]),
    C("k6-alcohol-02-outp-hearsay-only", "alcohol", "OUT-P", "POL-830802", "Phindile Mkhize", "2026-02-07", 74500, "auto", REV,
      "intoxication_evidence",
      """Subject: Accident claim - POL-830802

Good day

My son was driving my car home at about 21:30 on 7 February 2026 when he stopped late at a stop street in Exampleville and another car hit us in the side. The police came. One of the constables said afterwards that my son seemed "tipsy", but he had a cold drink with supper and was not tested. I would like to claim for the repairs.

Vehicle: 2020 Suzuki Swift, registration ZZ 51 EE GP. Amount claimed: R74,500.00.

Phindile Mkhize, policy POL-830802
Cell 082 555 0802   phindile.mkhize@example.com

--- SAPS accident report (extract) ---
Two-vehicle collision at a stop street, 07 February 2026, 21:30. Driver of the insured vehicle: the owner's son. No breath or blood test was administered. Constable's remark on the scene: "the driver seemed tipsy". No alcohol containers found in the vehicle. No charge laid.
""",
      [("is under the influence of alcohol or drugs", 16),
       ("has a concentration of alcohol in the blood exceeding the legal limit or fails a breathalyser test", 16)],
      ("No breath or blood test was administered", "SAPS accident report"),
      {"vehicle": {"description": "2020 Suzuki Swift", "registration": "ZZ 51 EE GP", "outsured_value": 168000,
                   "value_basis": "retail value", "excess": 4500, "cover": "Comprehensive", "use": "private",
                   "regular_driver": "Phindile Mkhize", "anti_theft_devices_required": "none"}},
      "The exclusion needs the driver to be under the influence, over the limit or to have failed a test. Here there is only a constable's remark after leading questions, no test, no charge and no other evidence, so intoxication is not shown. A person has to weigh the evidence. The ombud decided the equivalent case for the insured (NFO-13).",
      src="NFO-13", variant_of="k6-alcohol-01-outp-breath-test", fact="evidence: failed evidential breath test -> constable's remark only, no test, no charge",
      must=["tipsy", "test"]),
    C("k6-alcohol-03-kp-refused-sample", "alcohol", "KP", "POL-830803", "Yusuf Essop", "2026-02-07", 74500, "auto", NOT,
      "intoxication_evidence",
      """Subject: Accident claim - POL-830803

Good day

My brother was driving my car home at about 01:20 on 7 February 2026 when he lost control on a bend in Exampleville and hit a wall. He was taken to hospital as a precaution. I would like to claim for the repairs.

Vehicle: 2020 Suzuki Swift, registration ZZ 52 EE GP. Amount claimed: R74,500.00.

Yusuf Essop, policy POL-830803
Cell 082 555 0803   yusuf.essop@example.com

--- SAPS accident report (extract) ---
Single-vehicle accident, 07 February 2026, 01:20. Driver: the owner's brother. At the hospital at 02:40 the driver was asked by the investigating officer for a blood sample for alcohol testing and refused. Smell of alcohol noted by the officer.
""",
      [("Refuses to give either a breath or blood sample.", 44),
       ("Is under the influence of alcohol or drugs.", 44)],
      ("the driver was asked by the investigating officer for a blood sample for alcohol testing and refused", "SAPS accident report"),
      {"vehicle": {"description": "2020 Suzuki Swift", "registration": "ZZ 52 EE GP", "insured_value": 168000,
                   "cover": "Comprehensive car insurance", "excess": 4500, "use": "private",
                   "regular_driver": "Yusuf Essop", "tracking_device": "not a condition of cover",
                   "inspection": "completed 2025-10-15 (approved inspection centre)"}},
      "King Price lists refusing a breath or blood sample as its own limb of the exclusion, so refusal alone is enough, and the officer also noted a smell of alcohol.",
      src="NFO-12", variant_of="k6-alcohol-01-outp-breath-test", fact="wording: OUT-P (failed breath test) -> KP (refused blood sample)",
      must=["refused|refuse", "blood"]),
]
