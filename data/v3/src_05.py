from v3_common import C, COV, REV, NOT, sig

GROUP_SPLIT = {"kettle": "dev", "unoccupied": "heldout", "geyser": "heldout", "surge": "dev"}

DISC_OPT = ("You may choose any of the following benefits and these will only be covered if shown in your Plan Schedule", 33)
DISC_UNOCC_OPT = ("We will cover you for loss or damage if your building is unoccupied for a period of more than 60 consecutive days.", 33)
DISC_UNOCC_EXCL = ("Loss or damage where your building is unoccupied for a period of more than 60 consecutive days, unless you have chosen the optional benefit as shown in your Plan Schedule", 34)
DISC_ADDR = "27 Aloe Lane, Exampleville, Gauteng"


def disc_home(options, excess=4000):
    return {"plan_schedule": {"plan": "Discovery Insure Core Plan (buildings)", "risk_address": DISC_ADDR,
                              "buildings_sum_insured": 1850000, "excess": excess, "optional_benefits": options}}


def miway_contents(surge):
    return {"coversheet": {"insured_items": [{"section": "Mihomestuff (household contents)", "risk_address": "27 Aloe Lane, Exampleville, Gauteng",
                                              "insured_value": 180000, "excess": 1500}],
                           "power_surge": surge}}


def surge_text(pol, who, phone, cause_line, doc_title, doc):
    first, last = who.lower().split()[0], who.lower().split()[-1]
    return f"""Subject: Microwave oven damaged - {pol}

Good day

On 27 September 2026 my microwave oven stopped working after the power came back. {cause_line} I would like to claim for a replacement.

Amount claimed: R2,800.00 (replacement microwave oven).

{who}, policy {pol}
Cell {phone}   {first}.{last}@example.com

--- {doc_title} ---
{doc}
"""


CLAIMS = [
    C("k6-kettle-05-miway-kettle", "kettle", "MIWAY", "POL-830105", "Gift Maluleke", "2026-05-14", 3200, "home", NOT,
      "closed_list_exclusion",
      """Subject: Household contents claim - dropped kettle - POL-830105

Good day

On 14 May 2026 my stainless steel kettle slipped out of my hand and fell onto the kitchen floor. The lid and hinge are bent beyond repair. Please pay for a replacement. The home is 27 Aloe Lane, Exampleville.

Amount claimed: R3,200.00

Gift Maluleke, policy POL-830105
Cell 082 555 0105   gift.maluleke@example.com

--- Assessor's note ---
Kettle, 1.7 litre, stainless steel. Lid and hinge bent beyond repair after the kettle was dropped on the tiled floor. Accidental damage. Replacement price R3,200.00.
""",
      [("There is no cover for accidental damage to any other items, appliances or furniture", 28),
       ("Accidental damage to the following items: Television sets Mirrors forming part of furniture Glass forming part of furniture", 28)],
      ("the kettle was dropped on the tiled floor", "assessor's note"),
      miway_contents("not noted"),
      "Miway covers accidental damage only to television sets, mirrors and glass in furniture, and says there is no cover for any other appliances. The kettle is an appliance.",
      src="NFO-07", variant_of="k6-kettle-01-outp-kettle", fact="wording: OUT-P -> MIWAY (same closed list)", must=["kettle", "appliance|any other items"]),

    # ---------------------------------------------------------------- unoccupied, Discovery optional benefit (NFO-17)
    C("k6-unocc-05-disc-75days-no-option", "unoccupied", "DISC", "POL-830205", "Pule Mokone", "2026-08-22", 21000, "home", NOT,
      "unoccupied_day_count",
      """Subject: Burglary damage to the house - POL-830205

Good day

We were abroad from 8 June 2026 and returned on 22 August 2026, so the house was empty for 75 days. When we came home the security gate and the front door had been forced open and some items were taken. I am claiming for the damage to the building only: the gate and the door and frame. Police case CAS 133/08/2026, Exampleville SAPS.

Amount claimed: R21,000.00 (security gate R9,500, door and frame R11,500).

Pule Mokone, policy POL-830205
Cell 082 555 0205   pule.mokone@example.com

--- SAPS case registration (copy) ---
Break-in discovered on 22 August 2026. Point of entry: front door and security gate, visible forced entry. The occupants were abroad from 8 June 2026 to 22 August 2026 (75 days).
""",
      [DISC_UNOCC_EXCL, DISC_OPT],
      ("(75 days)", "SAPS case registration"),
      disc_home(["Accidental damage (Core Plan option) - not chosen"]),
      "Discovery excludes loss while the building is unoccupied for more than 60 consecutive days unless the optional unoccupied benefit is shown in the Plan Schedule. The schedule does not show it.",
      src="NFO-17", variant_of="k6-unocc-02-outp-75days", fact="wording: OUT-P (theft excluded over 60 days) -> DISC (all loss excluded over 60 days unless optional benefit shown); claim for damage to the building",
      must=["75 days", "60 consecutive days|60 days", "optional"]),
    C("k6-unocc-06-disc-75days-option", "unoccupied", "DISC", "POL-830206", "Tsholo Mashaba", "2026-08-22", 21000, "home", COV,
      "unoccupied_day_count",
      """Subject: Burglary damage to the house - POL-830206

Good day

We were abroad from 8 June 2026 and returned on 22 August 2026, so the house was empty for 75 days. When we came home the security gate and the front door had been forced open and some items were taken. I am claiming for the damage to the building only: the gate and the door and frame. Police case CAS 134/08/2026, Exampleville SAPS.

Amount claimed: R21,000.00 (security gate R9,500, door and frame R11,500).

Tsholo Mashaba, policy POL-830206
Cell 082 555 0206   tsholo.mashaba@example.com

--- SAPS case registration (copy) ---
Break-in discovered on 22 August 2026. Point of entry: front door and security gate, visible forced entry. The occupants were abroad from 8 June 2026 to 22 August 2026 (75 days).
""",
      [DISC_UNOCC_OPT, DISC_OPT],
      ("visible forced entry", "SAPS case registration"),
      disc_home(["9.4.1 More than 60 consecutive days unoccupied - chosen"]),
      "Same facts as the previous claim, but the Plan Schedule shows the 'more than 60 consecutive days unoccupied' optional benefit, and the police report records the forced entry the benefit requires. Payable is R21,000 less the R4,000 excess.",
      src="NFO-17", variant_of="k6-unocc-05-disc-75days-no-option", fact="schedule: optional unoccupied benefit not chosen -> chosen",
      payable=17000, must=["75 days", "optional", "forced"]),

    # ---------------------------------------------------------------- geyser burst, Discovery optional benefit (OSTI-09)
    C("k6-geyser-03-disc-option", "geyser", "DISC", "POL-831503", "Sipho Mazibuko", "2026-08-09", 18800, "home", COV,
      "wear_and_tear_burst",
      """Subject: Burst geyser claim - POL-831503

Good day

On 9 August 2026 our 11-year-old geyser burst and flooded the ceiling in the passage. We had it replaced the same day. The plumber's report is attached.

Amount claimed: R18,800.00 (new geyser R9,800, plumber R1,600, ceiling repairs R7,400).

Sipho Mazibuko, policy POL-831503
Cell 082 555 1503   sipho.mazibuko@example.com

--- Plumber's report ---
Geyser (150 litre, 11 years old) split at the base of the tank. Cause: internal corrosion and general wear. Collapsed ceiling board in passage from escaped water. Replacement geyser R9,800.00, labour R1,600.00. Ceiling repair quote R7,400.00.
""",
      [("We will cover you for loss or damage from bursting, leaking or overflowing geysers or pressure-bearing pipes due to wear and tear, rust, decay or faulty workmanship.", 33), DISC_OPT],
      ("Cause: internal corrosion and general wear", "plumber's report"),
      disc_home(["9.4.3 Pressure-bearing pipes and water heating systems wear and tear - chosen"]),
      "On the Core Plan wear and tear is excluded, but the optional wear-and-tear benefit for geysers and pressure-bearing pipes is shown on this Plan Schedule and covers a burst due to rust or wear. Payable is R18,800 less the R4,000 excess; the benefit limit in the annexure is assumed to be above that.",
      src="OSTI-09", variant_of="k6-geyser-01-outp-corroded", fact="wording and schedule: OUT-P (covered as standard) -> DISC Core Plan with the optional wear-and-tear benefit chosen",
      payable=14800, must=["corrosion|wear", "9\\.4\\.3|optional"]),
    C("k6-geyser-04-disc-no-option", "geyser", "DISC", "POL-831504", "Nokuthula Msimang", "2026-08-09", 18800, "home", NOT,
      "wear_and_tear_burst",
      """Subject: Burst geyser claim - POL-831504

Good day

On 9 August 2026 our 11-year-old geyser burst and flooded the ceiling in the passage. We had it replaced the same day. The plumber's report is attached.

Amount claimed: R18,800.00 (new geyser R9,800, plumber R1,600, ceiling repairs R7,400).

Nokuthula Msimang, policy POL-831504
Cell 082 555 1504   nokuthula.msimang@example.com

--- Plumber's report ---
Geyser (150 litre, 11 years old) split at the base of the tank. Cause: internal corrosion and general wear. Collapsed ceiling board in passage from escaped water. Replacement geyser R9,800.00, labour R1,600.00. Ceiling repair quote R7,400.00.
""",
      [("You will not have cover where any of the following cause or contribute to loss or damage: Wear and tear, gradual operating causes or lack of maintenance", 34), DISC_OPT],
      ("Cause: internal corrosion and general wear", "plumber's report"),
      disc_home(["Accidental damage (Core Plan option) - not chosen"]),
      "Core Plan excludes wear and tear and the optional benefit for geysers is not on the Plan Schedule, so a burst caused by corrosion is not covered. The same facts are covered under OUT-P and NOT covered under Bryte.",
      src="OSTI-09", variant_of="k6-geyser-03-disc-option", fact="schedule: optional wear-and-tear benefit chosen -> not chosen", must=["corrosion|wear", "Core Plan"]),

    # ---------------------------------------------------------------- microwave: power surge or wear (NFO-06), Miway coversheet
    C("k6-surge-01-miway-noted", "surge", "MIWAY", "POL-832301", "Dineo Maseko", "2026-09-27", 2800, "home", COV,
      "surge_cover_on_schedule",
      surge_text("POL-832301", "Dineo Maseko", "082 555 2301",
                 "We had load shedding from 14:00 to 16:30 and the oven was plugged in when the supply returned.",
                 "Electrician's report",
                 "Microwave oven, 5 years old. Fuse and surge protection component blown on the control board, consistent with a power surge when supply was restored after load shedding (2.5 hours, 27 September 2026). Two other appliances at the property were damaged in the same event. Not repairable."),
      [("This exclusion does not apply to power surge incidents due to load shedding which remains covered following scheduled load shedding of up to a total of 12 consecutive hours, as long as power surge is noted on my Coversheet as covered.", 13)],
      ("consistent with a power surge when supply was restored after load shedding", "electrician's report"),
      miway_contents("covered (noted on Coversheet)"),
      "Miway covers a power surge after scheduled load shedding of up to 12 consecutive hours if power surge is noted on the Coversheet as covered. It is, and the load shedding lasted 2.5 hours. Payable is R2,800 less the R1,500 excess.",
      src="NFO-06", payable=1300, must=["surge", "load shedding", "Coversheet"]),
    C("k6-surge-02-miway-not-noted", "surge", "MIWAY", "POL-832302", "Jaco Burger", "2026-09-27", 2800, "home", NOT,
      "surge_cover_on_schedule",
      surge_text("POL-832302", "Jaco Burger", "082 555 2302",
                 "We had load shedding from 14:00 to 16:30 and the oven was plugged in when the supply returned.",
                 "Electrician's report",
                 "Microwave oven, 5 years old. Fuse and surge protection component blown on the control board, consistent with a power surge when supply was restored after load shedding (2.5 hours, 27 September 2026). Two other appliances at the property were damaged in the same event. Not repairable."),
      [("This exclusion does not apply to power surge incidents due to load shedding which remains covered following scheduled load shedding of up to a total of 12 consecutive hours, as long as power surge is noted on my Coversheet as covered.", 13)],
      ("consistent with a power surge when supply was restored after load shedding", "electrician's report"),
      miway_contents("not noted"),
      "Identical facts to the previous claim, but power surge is not noted on this Coversheet, so the electricity grid exclusion stands and the surge is not covered.",
      src="NFO-06", variant_of="k6-surge-01-miway-noted", fact="Coversheet: power surge covered -> not noted", must=["surge", "Coversheet"]),
    C("k6-surge-03-miway-component-failure", "surge", "MIWAY", "POL-832303", "Aaliyah Davids", "2026-09-27", 2800, "home", NOT,
      "surge_cover_on_schedule",
      surge_text("POL-832303", "Aaliyah Davids", "082 555 2303",
                 "We had load shedding from 14:00 to 16:30 and I think the oven was damaged by the power coming back.",
                 "Electrician's report",
                 "Microwave oven, 9 years old. Failed control board capacitor and worn door switch. Fuse intact; no sign of a power surge on the board or on any other appliance at the property. Cause: age-related component failure."),
      [("mechanical-, electrical- or electronic breakdown, defect or failure", 13)],
      ("no sign of a power surge on the board or on any other appliance", "electrician's report"),
      miway_contents("covered (noted on Coversheet)"),
      "Surge cover is on the Coversheet, but the electrician finds age-related component failure and no sign of a surge, so the cause is the excluded electrical breakdown and not a covered surge. The ombud upheld a similar rejection (NFO-06).",
      src="NFO-06", variant_of="k6-surge-01-miway-noted", fact="cause: surge after load shedding -> age-related component failure with no surge evidence", must=["surge", "age|wear|failure"]),
]

