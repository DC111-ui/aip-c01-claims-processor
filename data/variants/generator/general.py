"""Scenarios 001, 002, 003 (USD) and s1, s2 (ZAR)."""
from __future__ import annotations

from datetime import date

from common import (add, att, bank, cell, dmy, email, longd, num, us, us_phone, usd, worded, zar)

LC, NR, LNC = "LIKELY COVERED", "NEEDS REVIEW", "LIKELY NOT COVERED"


# ======================================================================================== 001 auto (USD)
def s001() -> None:
    N = "Maria Okafor"
    P = "POL-100234"

    def form(date_s, vehicle, amount, story, extra="", contact=True, k=1):
        c = f"\nPhone: {us_phone(k)}\nEmail: {email(N)}\n" if contact else "\n"
        return (f"AUTO CLAIM FORM\n\nClaimant name: {N}\nPolicy number: {P}\nDate of incident: {date_s}\n"
                f"Vehicle: {vehicle}\nTotal amount claimed: {usd(amount)}\n{c}\nDescription of incident:\n{story}\n{extra}")

    add("001", 1, "rear-ended-new-facts", "paraphrase",
        form("2026-03-19", "2021 Toyota Corolla", 2615.00,
             "I was waiting to turn left at Maple Road and Oak Street when a pickup hit the rear of my car.\n"
             "The bumper cover and trunk lid were crushed. The pickup driver gave me his insurance details.",
             "\nPolice report number: CPD-2026-040117\nRepair estimate attached from Eastside Collision: $2,615.00\n"),
        amount=2615.00, incident=date(2026, 3, 19), verdict=LC,
        policy_section="Covered Perils", policy_quote="Collision with another vehicle or object",
        doc_where="claim form", doc_quote="a pickup hit the rear of my car",
        notes="Rear-end collision, repair above $2,000 and a police report number is given. Baseline.",
        sections=["Covered Perils", "Claim Requirements"], mention=["collision|rear", "police"])

    add("001", 2, "lamp-post-under-2000-no-police", "boundary",
        f"Subject: claim for my car, pol-100234\n\nHi,\n\nOn the evening of 7 May 2026 I backed into a concrete lamp post in the car park of "
        f"the Riverside Mall. Rear bumper cracked and the left tail light is broken. I did not call the police, it was just me and the "
        f"post. Northside Auto Body quoted {usd(1850)} for the bumper and light, quote attached together with photos.\n\n"
        f"Thanks\n{N}\n418 Birch Lane, Dayton, OH 45402\nTel {us_phone(14)}\n{email(N)}",
        amount=1850.00, incident=date(2026, 5, 7), verdict=LC,
        policy_section="Claim Requirements",
        policy_quote="Collisions with an estimated repair cost above $2,000 require a police report number.",
        doc_where="email body", doc_quote="Northside Auto Body quoted $1,850.00 for the bumper and light",
        notes="Collision with an object. The repair estimate is below $2,000 so no police report number is required; "
              "a system that flags the missing report is wrong.",
        sections=["Covered Perils", "Claim Requirements"], mention=["collision|object", "2,000|below|under"])

    add("001", 3, "collision-over-2000-with-report", "boundary",
        form("2026-08-02", "2019 Honda Civic", 2450.00,
             "A delivery van pulled out of a side street and I clipped its rear corner. Both of us stayed at the scene and "
             "an officer attended. My front wing, bumper and headlight are damaged.",
             "\nPolice report number: DPD-2026-90311\nRepair estimate attached from Lakeview Collision: $2,450.00\n", k=22),
        amount=2450.00, incident=date(2026, 8, 2), verdict=LC,
        policy_section="Claim Requirements",
        policy_quote="Collisions with an estimated repair cost above $2,000 require a police report number.",
        doc_where="claim form", doc_quote="Police report number: DPD-2026-90311",
        notes="Repair above $2,000 and the police report number is on the form. Covered collision.",
        sections=["Covered Perils", "Claim Requirements"], mention=["collision", "police|DPD-2026-90311"])

    add("001", 4, "hail-comprehensive", "peril_swap",
        f"AUTO CLAIM FORM\n\nClaimant name: MARIA OKAFOR\nPolicy number: pol-100234\nDate of incident: 11 June 2026\n"
        f"Vehicle: 2021 Toyota Corolla\nTotal amount claimed: {usd(4120.00)}\n\nDescription of incident:\n"
        f"A hailstorm hit while the car was parked outside my workplace. The hood, roof and trunk lid have dozens of dents "
        f"and the rear window is cracked. Repair estimate from Northside Auto Body for {usd(4120.00)} attached, with photos.\n\n"
        f"Contact: {us_phone(31)} / {email(N)}\n",
        amount=4120.00, incident=date(2026, 6, 11), verdict=LC,
        policy_section="Covered Perils", policy_quote="comprehensive damage from theft, fire, hail,",
        doc_where="claim form", doc_quote="A hailstorm hit while the car was parked outside my workplace.",
        notes="Hail is a listed comprehensive peril. Repairs are paid less the $500 deductible.",
        sections=["Covered Perils"], mention=["hail", "deductible|500"])

    add("001", 5, "falling-tree-branch", "peril_swap",
        f"Claim - {N} - {P}\n\nOn 28 September 2026 a large branch came off the oak tree on the street and fell onto the roof of my "
        f"parked car. Roof panel and windscreen damaged. Quote from Northside Auto Body: {usd(3275.00)}. Photos of the branch on the car attached.\n\n"
        f"{N}\n{us_phone(5)}\n{email(N)}\nRefund to account 000123456789, routing 000000000 (Example Bank)\n",
        amount=3275.00, incident=date(2026, 9, 28), verdict=LC,
        policy_section="Covered Perils", policy_quote="falling objects and vandalism",
        doc_where="claim text", doc_quote="a large branch came off the oak tree on the street and fell onto the roof of my parked car",
        notes="Falling objects are a listed comprehensive peril.",
        sections=["Covered Perils"], mention=["falling|branch"])

    add("001", 6, "attempted-theft-damage", "peril_swap",
        form("2026-10-13", "2021 Toyota Corolla", 1320.00,
             "Overnight someone smashed the driver's window and tore the ignition cover off trying to steal the car. They did not get it "
             "started and left it. Nothing was taken from inside. I reported it to the police the same morning.",
             "\nPolice report number: CPD-2026-155902\nRepair estimate attached from Northside Auto Body: $1,320.00\n", k=9),
        amount=1320.00, incident=date(2026, 10, 13), verdict=LC,
        policy_section="Covered Perils", policy_quote="comprehensive damage from theft, fire, hail,",
        doc_where="claim form", doc_quote="someone smashed the driver's window and tore the ignition cover off trying to steal the car",
        notes="Damage from attempted theft is comprehensive theft damage.",
        sections=["Covered Perils"], mention=["theft"])

    add("001", 7, "vandalism-keyed", "peril_swap",
        f"AUTO CLAIM FORM\n\nClaimant name: {N}\nPolicy number: {P}\nDate of incident: 2026-07-30\nVehicle: 2021 Toyota Corolla\n"
        f"Total amount claimed: {usd(1780.00)}\n\nDescription of incident:\nWhen I came out of the cinema I found a long key scratch along both "
        f"doors on the driver's side and the mirror cap snapped off. A parking attendant says it happened between 19:00 and 21:30. "
        f"Estimate attached from Eastside Collision for paint and the mirror: {usd(1780.00)}.\n\n{us_phone(48)}\n",
        amount=1780.00, incident=date(2026, 7, 30), verdict=LC,
        policy_section="Covered Perils", policy_quote="falling objects and vandalism",
        doc_where="claim form", doc_quote="I found a long key scratch along both doors on the driver's side",
        notes="Vandalism is listed. Under $2,000 so no police report number is required.",
        sections=["Covered Perils"], mention=["vandal"])

    add("001", 8, "rideshare-passenger", "fact_flip",
        form("2026-04-24", "2021 Toyota Corolla", 3390.00,
             "I was driving a fare for the Ridely rideshare app, with the passenger in the back seat and the trip started in the app, when "
             "a truck hit the left side of my car at an intersection. The truck driver was cited by the officer.",
             "\nPolice report number: CPD-2026-061277\nRepair estimate attached from Northside Auto Body: $3,390.00\n", k=60),
        amount=3390.00, incident=date(2026, 4, 24), verdict=LNC,
        policy_section="Exclusions", policy_quote="while the vehicle is used for paid rideshare or delivery work",
        doc_where="claim form", doc_quote="I was driving a fare for the Ridely rideshare app",
        notes="Collision is a covered peril but the car was being used for paid rideshare work.",
        sections=["Exclusions", "Covered Perils"], mention=["rideshare", "exclu"])

    add("001", 9, "food-delivery-shift", "fact_flip",
        f"Subject: accident claim {P}\n\nHello,\n\nI had an accident on Friday 20 March 2026. I was on a food delivery shift with the delivery app online and "
        f"had two orders in the car when I rear-ended a bus at the stop on Elm Street. Police came (report CPD-2026-033390). The front bumper, "
        f"hood and radiator are damaged. Repair estimate from Lakeview Collision is {usd(3120.00)}.\n\n{N}\n{us_phone(77)}\n{email(N)}\n",
        amount=3120.00, incident=date(2026, 3, 20), verdict=LNC,
        policy_section="Exclusions", policy_quote="while the vehicle is used for paid rideshare or delivery work",
        doc_where="email body", doc_quote="I was on a food delivery shift with the delivery app online and had two orders in the car",
        notes="Delivery work at the time of the loss excludes the claim.",
        sections=["Exclusions"], mention=["delivery", "exclu"])

    add("001", 10, "unlicensed-brother-driving", "fact_flip",
        form("2026-09-05", "2021 Toyota Corolla", 2980.00,
             "My brother borrowed the car and hit a parked van while reversing out of a driveway. He has never held a driver's licence. "
             "The van's owner has been given our details.",
             "\nPolice report number: CPD-2026-120455\nRepair estimate attached from Northside Auto Body: $2,980.00\n", k=18),
        amount=2980.00, incident=date(2026, 9, 5), verdict=LNC,
        policy_section="Exclusions", policy_quote="or while driven by an unlicensed driver.",
        doc_where="claim form", doc_quote="He has never held a driver's licence.",
        notes="Collision, but the driver held no licence.",
        sections=["Exclusions"], mention=["licen", "exclu"])

    add("001", 11, "engine-breakdown", "fact_flip",
        f"AUTO CLAIM FORM\n\nClaimant name: {N}\nPolicy number: {P}\nDate of incident: 2026-11-16\nVehicle: 2021 Toyota Corolla\n"
        f"Total amount claimed: {usd(3950.00)}\n\nDescription of incident:\nWhile I was driving on the highway the engine lost power and made a grinding noise. "
        f"The dealer says the timing chain has stretched and the engine needs to be rebuilt. No other vehicle or object was involved and there was "
        f"no impact. Dealer estimate attached: {usd(3950.00)}.\n",
        amount=3950.00, incident=date(2026, 11, 16), verdict=LNC,
        policy_section="Exclusions", policy_quote="Mechanical breakdown and normal wear and tear are not covered.",
        doc_where="claim form", doc_quote="No other vehicle or object was involved and there was no impact.",
        notes="Mechanical breakdown with no covered peril.",
        sections=["Exclusions", "Covered Perils"], mention=["mechanical|breakdown", "exclu"])

    add("001", 12, "track-day-timed-laps", "fact_flip",
        form("2026-10-10", "2021 Toyota Corolla", 5600.00,
             "I took part in a track day at Summit Hill circuit where drivers were timed over laps against each other. On my third timed lap I lost "
             "the rear end in a corner and hit the tyre wall. Repair estimate attached.",
             "\nPolice report number: n/a (private circuit)\nRepair estimate attached from Lakeview Collision: $5,600.00\n", k=33),
        amount=5600.00, incident=date(2026, 10, 10), verdict=LNC,
        policy_section="Exclusions", policy_quote="No cover for damage while racing or speed testing,",
        doc_where="claim form", doc_quote="drivers were timed over laps against each other",
        notes="Collision damage while racing. The $2,000 police report rule is moot because the exclusion decides.",
        sections=["Exclusions"], mention=["racing|timed", "exclu"])


# ===================================================================================== 002 home (USD)
def s002() -> None:
    N = "James Whitfield"
    P = "POL-200871"
    sig = f"{N}\n14 Larchmont Road, Springfield, IL 62704\nPhone: (217) 555-0143\nEmail: {email(N)}"

    add("002", 1, "washing-machine-hose-burst", "paraphrase",
        f"Subject: Claim - burst hose, laundry room - {P}\n\nGood morning,\n\nOn Sunday 14 June 2026 the inlet hose of our washing machine split while the machine was "
        f"running and we were out. We came home to water across the laundry and the hall. The plumber said the hose burst and there was no sign of an earlier leak. "
        f"I turned off the supply at the main valve straight away.\n\nThe contractor's itemised invoice for drying the floors and replacing the vinyl flooring is "
        f"three thousand one hundred and eighty dollars ({usd(3180.00)}). Photos attached.\n\n(Last year I had a claim of $640 for a stolen bicycle.)\n\n{sig}",
        amount=3180.00, incident=date(2026, 6, 14), verdict=LC,
        policy_section="Covered Perils", policy_quote="Sudden and accidental discharge of water from plumbing, heating or appliances;",
        doc_where="email body", doc_quote="the inlet hose of our washing machine split while the machine was running",
        notes="Sudden discharge from an appliance. Distractor: unrelated prior claim amount.",
        sections=["Covered Perils"], mention=["sudden", "appliance|hose"])

    add("002", 2, "boiler-burst-distractor-amount", "distractor",
        f"Hi,\n\nI'm claiming under {P.lower()} for a burst heating pipe in the utility room on 22 November 2026 around 05:00. The pipe joint blew apart, the plumber "
        f"has replaced it and says it was a sudden failure, pipe and fittings were in good order. The boiler room floor and two walls got soaked. The restoration "
        f"company invoice is {usd(5730.00)} (this includes $450 for the plumber's call-out). In 2025 I claimed $2,900 for storm damage to the fence, that one was settled.\n\n{sig}",
        amount=5730.00, incident=date(2026, 11, 22), verdict=LC,
        policy_section="Covered Perils", policy_quote="Sudden and accidental discharge of water from plumbing, heating or appliances;",
        doc_where="email body", doc_quote="says it was a sudden failure, pipe and fittings were in good order",
        notes="Heating pipe burst, plumber states sudden. Prior claim amount is a distractor.",
        sections=["Covered Perils"], mention=["sudden", "heating|pipe"])

    add("002", 3, "hail-roof-and-windows", "peril_swap",
        f"HOMEOWNER CLAIM\n\nName: {N}\nPolicy: {P}\nDate of loss: 2026-05-17\nAmount claimed: {usd(8460.00)}\n\nA hailstorm hit Springfield on the afternoon of "
        f"17 May 2026. Hail broke two skylight panes and cracked about forty roof tiles. Roofer's itemised invoice attached for {usd(8460.00)}, with photos "
        f"of the damaged tiles. I put a tarp over the roof the same evening.\n\n{sig}",
        amount=8460.00, incident=date(2026, 5, 17), verdict=LC,
        policy_section="Covered Perils", policy_quote="windstorm and hail; theft.",
        doc_where="claim text", doc_quote="A hailstorm hit Springfield on the afternoon of 17 May 2026.",
        notes="Hail is a covered peril.",
        sections=["Covered Perils"], mention=["hail"])

    add("002", 4, "theft-of-electronics", "peril_swap",
        f"Subject: theft claim {P}\n\nSomeone broke into our house on 9 January 2027 while we were at my sister's. They forced the back door and took a television, "
        f"a laptop and a games console. I reported it to the police the same day (report SPD-27-00418). Receipts attached. Total {usd(3400.00)}.\n\n{sig}",
        amount=3400.00, incident=date(2027, 1, 9), verdict=LC,
        policy_section="Covered Perils", policy_quote="windstorm and hail; theft.",
        doc_where="email body", doc_quote="They forced the back door and took a television, a laptop and a games console.",
        notes="Theft is a covered peril.",
        sections=["Covered Perils"], mention=["theft"])

    add("002", 5, "kitchen-fire", "peril_swap",
        f"Claim for fire damage - {N} - {P}\n\nOn 30 October 2026 at about 19:15 a pan fire spread to the extractor hood and the cabinets above the stove. The fire "
        f"brigade put it out. Smoke damaged the kitchen and dining room. The contractor's invoice for cabinets, repainting and smoke cleaning is {usd(12600.00)}. "
        f"Fire brigade report no. FB-2026-3391 attached.\n\n{sig}",
        amount=12600.00, incident=date(2026, 10, 30), verdict=LC,
        policy_section="Covered Perils", policy_quote="fire and smoke;",
        doc_where="claim text", doc_quote="a pan fire spread to the extractor hood and the cabinets above the stove",
        notes="Fire and smoke are covered.",
        sections=["Covered Perils"], mention=["fire|smoke"])

    add("002", 6, "pipe-in-wall-tear-out", "peril_swap",
        f"Subject: pipe burst behind bathroom wall - {P}\n\nOn Tuesday 21 July 2026 the supply pipe inside the bathroom wall burst. The plumber confirmed a sudden failure "
        f"of the pipe joint. To reach it he had to cut open the tiled wall and afterwards the wall was re-tiled. Invoice from the plumber and tiler: "
        f"pipe repair $380.00, tearing out and replacing the wall tiles and board $2,240.00, total {usd(2620.00)}.\n\n{sig}",
        amount=2620.00, incident=date(2026, 7, 21), verdict=LC,
        policy_section="Covered Perils",
        policy_quote="Includes the cost of tearing out and replacing the part of the building needed to reach the damaged system.",
        doc_where="email body", doc_quote="The plumber confirmed a sudden failure of the pipe joint.",
        notes="Tear-out cost is included in the wording.",
        sections=["Covered Perils"], mention=["tear|wall", "sudden"])

    add("002", 7, "mould-after-sudden-burst", "peril_swap",
        f"Subject: {P} - burst pipe and mould\n\nOn 4 April 2026 a pipe under the upstairs bathroom basin burst suddenly (plumber's note: 'sudden failure of compression fitting, "
        f"no previous leak'). The ceiling below was soaked. We dried it but by 20 April there was mould on the lounge ceiling that the water came through. "
        f"Invoice for the repair, ceiling replacement and mould treatment: {usd(4780.00)}.\n\n{sig}",
        amount=4780.00, incident=date(2026, 4, 4), verdict=LC,
        policy_section="Exclusions", policy_quote="mould unless it results directly from a covered sudden discharge.",
        doc_where="email body", doc_quote="sudden failure of compression fitting, no previous leak",
        notes="Mould is excluded unless it results directly from a covered sudden discharge. It does here.",
        sections=["Exclusions", "Covered Perils"], mention=["mould", "sudden"])

    add("002", 8, "slow-leak-for-months", "fact_flip",
        f"Subject: Water damage claim - bathroom - {P}\n\nHello,\n\nOn 12 August 2026 I discovered the bathroom floor was soft and the ceiling below was stained. The plumber's "
        f"written report says: 'Slow leak at the shower waste, water has been seeping for several months. Floor joists rotted.' Contractor's invoice for the "
        f"floor and ceiling is {usd(6150.00)}. Photos attached.\n\n{sig}",
        amount=6150.00, incident=date(2026, 8, 12), verdict=LNC,
        policy_section="Exclusions",
        policy_quote="Damage from water that leaked or seeped continuously over weeks or months,",
        doc_where="email body", doc_quote="water has been seeping for several months",
        notes="Continuous seepage over months is excluded.",
        sections=["Exclusions", "Covered Perils"], mention=["seep|months", "exclu"])

    add("002", 9, "surface-water-flood", "fact_flip",
        f"Claim - flood damage to basement - {N} - {P}\n\nAfter the storm on 6 September 2026 the creek behind our house overflowed and surface water ran into the basement. "
        f"About ten inches of water stood in it. The cleaning company's invoice and the replacement of the carpet and boiler controls come to {usd(7840.00)}. "
        f"No pipe or appliance failed.\n\n{sig}",
        amount=7840.00, incident=date(2026, 9, 6), verdict=LNC,
        policy_section="Exclusions", policy_quote="flood or surface water,",
        doc_where="claim text", doc_quote="the creek behind our house overflowed and surface water ran into the basement",
        notes="Flood and surface water are excluded. No sudden discharge from plumbing.",
        sections=["Exclusions"], mention=["flood|surface", "exclu"])

    add("002", 10, "sewer-backup-no-endorsement", "fact_flip",
        f"Subject: sewer backup claim {P}\n\nOn 15 December 2026 the main drain backed up and sewage came up through the downstairs shower drain and the floor drain. "
        f"We only have the standard homeowners policy, no extras or endorsements. Cleaning and flooring replacement invoice: {usd(5290.00)}.\n\n{sig}",
        amount=5290.00, incident=date(2026, 12, 15), verdict=LNC,
        policy_section="Exclusions", policy_quote="sewer backup unless the endorsement is purchased,",
        doc_where="email body", doc_quote="We only have the standard homeowners policy, no extras or endorsements.",
        notes="Sewer backup is excluded unless the endorsement is purchased, and the claimant says it was not.",
        sections=["Exclusions"], mention=["sewer", "endorsement"])

    add("002", 11, "mould-ventilation", "fact_flip",
        f"HOMEOWNER CLAIM\n\nName: {N}\nPolicy: {P}\nDate discovered: 2026-10-22\nAmount claimed: {usd(2340.00)}\n\nBlack mould has spread over the bathroom ceiling and the wall behind "
        f"the toilet. The mould specialist's report says the cause is condensation from poor ventilation and the extractor fan being broken for over a year. "
        f"There has been no burst pipe or other water event. Invoice for mould removal and repainting: {usd(2340.00)}.\n\n{sig}",
        amount=2340.00, incident=date(2026, 10, 22), verdict=LNC,
        policy_section="Exclusions", policy_quote="and mould unless it results directly from a covered sudden discharge.",
        doc_where="claim text", doc_quote="There has been no burst pipe or other water event.",
        notes="Mould not resulting from a covered sudden discharge is excluded.",
        sections=["Exclusions"], mention=["mould", "exclu"])

    add("002", 12, "roof-worn-out-leak", "fact_flip",
        f"Subject: roof leak {P}\n\nDuring rain on 2 March 2026 water came through the roof into the spare bedroom. The roofer's invoice says: 'Roof covering is 28 years old and has "
        f"perished; flashing corroded through. Damage is due to age and wear.' He replaced the covering and flashing, and we need the bedroom ceiling and carpet "
        f"replaced. Total {usd(9420.00)}.\n\n{sig}",
        amount=9420.00, incident=date(2026, 3, 2), verdict=LNC,
        policy_section="Exclusions", policy_quote="wear and tear,",
        doc_where="email body", doc_quote="Damage is due to age and wear.",
        notes="Wear and tear is excluded. Not a sudden discharge and not hail or windstorm.",
        sections=["Exclusions"], mention=["wear"])


# =================================================================================== 003 travel (USD)
def s003() -> None:
    N = "Priya Raman"
    P = "POL-300552"
    ident = f"\nFor identity verification my SSN is 000-12-3456. Please refund to my card\n5555 5555 5555 4444. You can reach me on +1 415 555 0142 or {email(N)}."

    add("003", 1, "bag-stolen-within-caps", "boundary",
        f"travel claim -- {N.upper()} -- pol no {P}\n\nhello, my bag was snatched from my shoulder by a man on a scooter outside a restaurant in porto on 14/08/2026 at around 21:30. "
        f"I went to the PSP the same night at 23:10, report ref PT-55012, "
        f"written report attached.\n\nWhat I'm claiming:\n  clothes                      410.00\n  camera                       480.00\n  tablet                       390.00\n"
        f"  toiletries and chargers      110.00\n  TOTAL                        USD 1,390.00\n{ident}\n",
        amount=1390.00, incident=date(2026, 8, 14), verdict=LC,
        policy_section="Baggage and Personal Items",
        policy_quote="Lost, stolen or damaged baggage is covered up to $1,500 per trip, with a maximum of $500 for any single item.",
        doc_where="claim text", doc_quote="I went to the PSP the same night at 23:10, report ref PT-55012",
        notes="Total under $1,500, no item above $500, reported to police within 24 hours with a written report. Contains SSN and card number.",
        sections=["Baggage and Personal Items"], mention=["police", "1,500|500"])

    add("003", 2, "medical-only-within-limit", "paraphrase",
        f"Travel insurance claim\nName: {N}\nPolicy: {P}\n\nOn 3 July 2026 I slipped on wet steps at the Alfama viewpoint in Lisbon and broke my wrist. I was treated at "
        f"Hospital de Santa Maria the same day (X-ray, cast, follow-up). Itemised hospital bills and the treating doctor's report are attached.\n\n"
        f"  Emergency treatment and X-ray      1,850.00\n  Orthopaedic follow-up                 760.00\n  Medication and brace                  240.00\n"
        f"  TOTAL                         USD 2,850.00\n\nCard for refund: 4111 1111 1111 1111\nPhone +1 415 555 0177 / {email(N)}\n",
        amount=2850.00, incident=date(2026, 7, 3), verdict=LC,
        policy_section="Emergency Medical",
        policy_quote="Emergency medical and hospital treatment abroad is covered up to the policy limit.",
        doc_where="claim text", doc_quote="Itemised hospital bills and the treating doctor's report are attached.",
        notes="Emergency treatment abroad under the $5,000 limit, bills and doctor's report provided.",
        sections=["Emergency Medical"], mention=["medical", "doctor|bills"])

    add("003", 3, "pre-existing-condition", "fact_flip",
        f"travel claim -- {N} -- {P.lower()}\n\nI was taken to hospital in Madrid on 9/8/2026 with severe chest pain and kept for three days. The treating doctor's report says: "
        f"'Acute episode of a long-standing heart condition, diagnosed in 2023 and treated since.' Hospital invoice and doctor's report attached.\n\n"
        f"  Hospital stay and tests    3,900.00\n  Ambulance                    260.00\n  TOTAL                USD 4,160.00\n{ident}\n",
        amount=4160.00, incident=date(2026, 8, 9), verdict=LNC,
        policy_section="Exclusions", policy_quote="Pre-existing medical conditions,",
        doc_where="claim text", doc_quote="Acute episode of a long-standing heart condition, diagnosed in 2023 and treated since.",
        notes="Medical claim for a pre-existing condition, stated in the doctor's report.",
        sections=["Exclusions", "Emergency Medical"], mention=["pre-existing", "exclu"])

    add("003", 4, "theft-not-reported-to-police", "fact_flip",
        f"travel insurance claim: {N}, {P}\n\nMy rucksack was stolen from the hostel dormitory in Barcelona on 25/07/2026. I did not report it to the police because I was told "
        f"it was not worth it and I was leaving the next day. Items: jacket 220.00, shoes 140.00, headphones 180.00, power bank 60.00. TOTAL USD 600.00.\n{ident}\n",
        amount=600.00, incident=date(2026, 7, 25), verdict=LNC,
        policy_section="Exclusions", policy_quote="and losses not reported to police.",
        doc_where="claim text", doc_quote="I did not report it to the police",
        notes="Theft never reported to police is excluded, and the baggage section requires a police report.",
        sections=["Exclusions", "Baggage and Personal Items"], mention=["police", "exclu"])

    add("003", 5, "unattended-bag-cafe", "fact_flip",
        f"travel claim -- {N} -- {P}\n\nI left my backpack on a chair at a cafe terrace in Rome on 11/09/2026 while I went inside to order and talk to the owner for about ten minutes. "
        f"When I came back it was gone. I reported it to the polizia within two hours (report no. RM-2026-7741, written report attached).\n  backpack 90.00\n  jacket 180.00\n"
        f"  sunglasses 140.00\n  TOTAL USD 410.00\n{ident}\n",
        amount=410.00, incident=date(2026, 9, 11), verdict=LNC,
        policy_section="Exclusions", policy_quote="unattended baggage,",
        doc_where="claim text", doc_quote="I left my backpack on a chair at a cafe terrace in Rome on 11/09/2026 while I went inside to order",
        notes="Reported to police in time, but the baggage was unattended.",
        sections=["Exclusions"], mention=["unattended", "exclu"])

    add("003", 6, "do-not-travel-advisory-before-booking", "fact_flip",
        f"Travel claim - {N} - {P}\n\nI booked my trip on 2 June 2026 and travelled to the Karakoram region. The government travel advisory for that region was issued on "
        f"20 May 2026 and says 'do not travel'. On 18/07/2026 I got a severe stomach infection and was treated at a clinic in Skardu. Invoices and the doctor's report attached.\n"
        f"  Clinic treatment 1,120.00\n  Medication 190.00\n  TOTAL USD 1,310.00\n{ident}\n",
        amount=1310.00, incident=date(2026, 7, 18), verdict=LNC,
        policy_section="Exclusions",
        policy_quote="travel to destinations with a government \"do not travel\" advisory issued before booking,",
        doc_where="claim text", doc_quote="The government travel advisory for that region was issued on 20 May 2026 and says 'do not travel'.",
        notes="Advisory issued on 20 May, trip booked 2 June: the advisory pre-dates booking.",
        sections=["Exclusions"], mention=["advisory", "exclu"])

    add("003", 7, "theft-reported-after-44-hours", "fact_flip",
        f"travel claim -- {N.upper()} -- {P}\n\nmy suitcase was taken from a luggage rack on the train to Prague on 14/07/2026 at about 15:00. I only found a police station on "
        f"16/07/2026 at 11:00 and filed the report then (ref CZ-88213, written report attached).\n  clothes 400.00\n  camera 450.00\n  toiletries 80.00\n  TOTAL USD 930.00\n{ident}\n",
        amount=930.00, incident=date(2026, 7, 14), verdict=LNC,
        policy_section="Baggage and Personal Items",
        policy_quote="Theft must be reported to local police within 24 hours and a written police report provided.",
        doc_where="claim text", doc_quote="I only found a police station on 16/07/2026 at 11:00 and filed the report then",
        notes="Theft at 15:00 on 14 July, report at 11:00 on 16 July: 44 hours.",
        sections=["Baggage and Personal Items"], mention=["24 hours", "police"])

    add("003", 8, "theft-reported-in-21-hours", "boundary",
        f"travel claim -- {N} -- {P}\n\nbag snatched from my shoulder on a tram in Vienna on 05/08/2026 at about 21:30. "
        f"I was too upset to go that night and went to the police at 19:00 on 06/08/2026 once I was back from a day trip. Written report attached, ref AT-31470.\n"
        f"  clothes 380.00\n  e-reader 220.00\n  watch 340.00\n  TOTAL USD 940.00\n{ident}\n",
        amount=940.00, incident=date(2026, 8, 5), verdict=LC,
        policy_section="Baggage and Personal Items",
        policy_quote="Theft must be reported to local police within 24 hours and a written police report provided.",
        doc_where="claim text", doc_quote="went to the police at 19:00 on 06/08/2026",
        notes="Theft about 21:30 on 5 Aug, report at 19:00 on 6 Aug: within 24 hours. Items each under $500, total under $1,500.",
        sections=["Baggage and Personal Items"], mention=["police", "24 hours"])

    add("003", 9, "cancellation-illness-doctors-note", "peril_swap",
        f"Trip cancellation claim\n{N} / {P}\n\nI had to cancel my trip to Japan (departure 19 August 2026) because I was diagnosed with appendicitis on 15/08/2026 and had surgery. "
        f"The surgeon's letter confirming that I could not travel is attached as the doctor's note. Non-refundable flights and hotel: flights 1,640.00, hotel 780.00, "
        f"tour deposit 420.00. TOTAL USD 2,840.00.\n{ident}\n",
        amount=2840.00, incident=date(2026, 8, 15), verdict=LC,
        policy_section="Trip Cancellation",
        policy_quote="Non-refundable trip costs are covered if the trip is cancelled because of the insured person's illness or injury, confirmed by a doctor's note.",
        doc_where="claim text", doc_quote="The surgeon's letter confirming that I could not travel is attached as the doctor's note.",
        notes="Cancellation because of illness, confirmed by a doctor's note.",
        sections=["Trip Cancellation"], mention=["cancel", "doctor"])

    add("003", 10, "cancellation-work-reasons", "fact_flip",
        f"Trip cancellation claim\n{N} / {P}\n\nI cancelled my holiday to Greece (departure 12 July 2026) on 05/07/2026 because my employer asked me to lead a project launch that week. "
        f"I was healthy. Non-refundable flights 1,380.00 and villa deposit 900.00. TOTAL USD 2,280.00.\n{ident}\n",
        amount=2280.00, incident=date(2026, 7, 5), verdict=LNC,
        policy_section="Trip Cancellation",
        policy_quote="Non-refundable trip costs are covered if the trip is cancelled because of the insured person's illness or injury,",
        doc_where="claim text", doc_quote="because my employer asked me to lead a project launch that week. I was healthy.",
        notes="Cancellation is covered only for illness or injury. Work reasons are not covered.",
        sections=["Trip Cancellation"], mention=["cancel", "illness"])

    add("003", 11, "total-above-limit-medical-and-bags", "rule_flag",
        f"travel insurance claim -- {N.upper()} -- pol no {P}\n\nhi, on 21/07/2026 my case was stolen from the airport shuttle in Athens (reported to the police the same hour, report ref GR-40021). "
        f"On the 23rd I was treated in hospital for food poisoning.\n\nWhat I'm claiming:\n  clothes and shoes                 1,260.00\n  phone                               230.00\n"
        f"  hospital treatment and tests      4,400.00\n  -------------------------------------------\n  TOTAL                        USD 5,890.00\n{ident}\n",
        amount=5890.00, incident=date(2026, 7, 21), verdict=NR,
        policy_section="Coverage Limit", policy_quote="Coverage Limit: $5,000",
        doc_where="claim text", doc_quote="TOTAL                        USD 5,890.00",
        notes="Total claimed is above the $5,000 limit, which raises the claim_amount rule flag. Follows the convention of the original claim-003.",
        sections=["Baggage and Personal Items", "Emergency Medical"], mention=["5,000|limit", "review"])

    add("003", 12, "total-above-limit-electronics", "rule_flag",
        f"Travel claim -- {N} -- {P}\n\nOn 08/09/2026 a thief took my bag from the bus in Seville while I was seated next to it; I reported it to the police the same afternoon "
        f"(ref ES-1170-26). Items: laptop 1,900.00, tablet 800.00, noise-cancelling headphones 350.00, clothes 700.00, medication 150.00. On 10/09 I also saw a doctor "
        f"for a sprained ankle (1,600.00). TOTAL USD 5,500.00.\n{ident}\n",
        amount=5500.00, incident=date(2026, 9, 8), verdict=NR,
        policy_section="Coverage Limit", policy_quote="Coverage Limit: $5,000",
        doc_where="claim text", doc_quote="TOTAL USD 5,500.00",
        notes="Total above the $5,000 limit (flag) and electronics above the $500 single-item cap. Follows the convention of the original claim-003.",
        sections=["Baggage and Personal Items"], mention=["5,000|limit", "500"])


# ====================================================================================== s1 hail (ZAR)
def s1() -> None:
    N = "Nokuthula Dlamini"
    P = "POL-710204"

    def sig(k, cellfmt=False):
        return f"Claimant: {N}\nPolicy number: {P.lower() if k % 2 else P}\nRegistration: CY 41 TR GP\nCell: {cell(k, cellfmt)}\nEmail: {email(N)}"

    add("s1", 1, "dents-and-sunroof-short-note", "paraphrase",
        f"Hi, hail on Thursday 3 December 2026 around 15:20 at the Menlyn parking, I was in the open. Dents on the bonnet, roof and boot, and the panoramic roof glass cracked. "
        f"Driveable. Quote from Highveld Dent Specialists below:\n  PDR bonnet, roof, boot    {zar(18900)}\n  Sunroof glass             {zar(5400)}\n  Total                     {zar(24300)}\n\n"
        f"{sig(41)}\n",
        amount=24300.0, incident=date(2026, 12, 3), verdict=LC, payable=17800.0,
        policy_section="Excess", policy_quote="Where glass and other parts are damaged in the same event, one claim is made and the Basic Excess applies once.",
        doc_where="email body", doc_quote="Dents on the bonnet, roof and boot, and the panoramic roof glass cracked.",
        notes="Glass plus body in one event: Basic Excess R6,500 once. 24,300 - 6,500 = 17,800.",
        sections=["Covered Perils", "Excess"], mention=["hail", "excess|R6[ ,]?500"])

    add("s1", 2, "windscreen-only-glass-excess", "boundary",
        f"Subject: Windscreen cracked by hail - {P}\n\nGood day,\n\nOn Sunday 10 January 2027 hail hit Pretoria East at about 17:10. The car was in the open at the Woodlands centre. "
        f"The windscreen cracked in two places. Nothing else is damaged, the body is fine. Replacement quote (attached) is {zar(4200)} including fitting.\n\n{sig(52)}\n",
        amount=4200.0, incident=date(2027, 1, 10), verdict=LC, payable=3450.0,
        policy_section="Excess", policy_quote="Where a claim involves glass only, the glass Excess applies.",
        doc_where="email body", doc_quote="Nothing else is damaged, the body is fine.",
        notes="Glass-only claim: Excess R750. 4,200 - 750 = 3,450. Applying R6,500 is the failure.",
        sections=["Covered Perils", "Excess"], mention=["hail", "750", "glass"])

    add("s1", 3, "glass-and-body-with-prior-claim", "distractor",
        f"Good day,\n\nMy car was hit by hail on Friday 20 November 2026 at about 14:05 while parked at the Brooklyn Mall. Bonnet and boot dented, and the rear window and a side window "
        f"cracked. Highveld Dent Specialists quote (attached):\n  Paintless dent repair, bonnet and boot        {zar(12600)}\n  Replace rear window and one side window   {zar(7350)}\n"
        f"  TOTAL                                      {zar(19950)}\n\n(In March 2026 I claimed {zar(750)} for a cracked windscreen and in 2025 R3 900 for a bumper, both settled.)\n\n{sig(63, True)}\n",
        amount=19950.0, incident=date(2026, 11, 20), verdict=LC, payable=13450.0,
        policy_section="Excess", policy_quote="Where glass and other parts are damaged in the same event, one claim is made and the Basic Excess applies once.",
        doc_where="email body", doc_quote="Bonnet and boot dented, and the rear window and a side window cracked.",
        notes="Glass and other parts in the same event: Basic Excess R6,500 once, not the R750 glass excess. 19,950 - 6,500 = 13,450. Prior claims are distractors.",
        sections=["Covered Perils", "Excess"], mention=["hail", "excess|R6[ ,]?500"])

    add("s1", 4, "two-windows-only", "boundary",
        f"Claim - hail - {P}\n\nSaturday 6 February 2027 at about 16:30 a hailstorm over Centurion. Only the rear windscreen and the driver's side window broke. The body panels have no dents. "
        f"Quote for the two glass replacements: rear windscreen {zar(3600, 'comma')}, side window {zar(2250, 'comma')}, total {zar(5850, 'comma')}.\n\n{sig(7)}\n",
        amount=5850.0, incident=date(2027, 2, 6), verdict=LC, payable=5100.0,
        policy_section="Excess", policy_quote="Where a claim involves glass only, the glass Excess applies.",
        doc_where="claim text", doc_quote="The body panels have no dents.",
        notes="Glass only: R750. 5,850 - 750 = 5,100.",
        sections=["Covered Perils", "Excess"], mention=["hail", "750"])

    add("s1", 5, "conventional-panel-repair", "paraphrase",
        f"MOTOR CLAIM - HAIL\nName: {N}\nPolicy: {P}\nDate: 2026-12-18\nPlace: Hatfield, Pretoria\n\nA severe hailstorm on the afternoon of 18 December 2026 dented the roof, bonnet, "
        f"both front doors and the boot. The dents are too deep for paintless repair so the approved repairer will panel-beat and respray. Quote {zar(38700, 'comma')} "
        f"attached. The car was parked in the open and could not be covered.\n\nCell {cell(88)}  {email(N)}\n",
        amount=38700.0, incident=date(2026, 12, 18), verdict=LC, payable=32200.0,
        policy_section="Covered Perils", policy_quote="We will repair the damage at an approved repairer",
        doc_where="claim text", doc_quote="A severe hailstorm on the afternoon of 18 December 2026 dented the roof, bonnet",
        notes="Hail is covered regardless of repair method. 38,700 - 6,500 = 32,200.",
        sections=["Covered Perils", "Excess"], mention=["hail", "excess|R6[ ,]?500"])

    add("s1", 6, "flood-in-basement-parking", "peril_swap",
        f"Subject: Flood damage - {P}\n\nGood day,\n\nOn Tuesday 12 January 2027 a flash flood filled the basement parking at the Arcadia office block where I park. Water reached the seats. "
        f"The motor dealer's assessor quote to dry out, replace the carpets, electronic modules and door trims: {zar(52400, 'comma')}. The car is not driveable.\n\n{sig(19)}\n",
        amount=52400.0, incident=date(2027, 1, 12), verdict=LC, payable=45900.0,
        policy_section="Covered Perils", policy_quote="2.3 Fire, lightning, explosion, storm, hail, flood and windstorm:",
        doc_where="email body", doc_quote="a flash flood filled the basement parking at the Arcadia office block where I park",
        notes="Flood is a covered peril under 2.3. 52,400 - 6,500 = 45,900.",
        sections=["Covered Perils", "Excess"], mention=["flood", "excess|R6[ ,]?500"])

    add("s1", 7, "collision-with-barrier", "peril_swap",
        f"MOTOR CLAIM FORM\nName: {N}\nPolicy: {P}\nDate of accident: 15 May 2026\nPlace: N4 near Bronkhorstspruit\n\nA truck cut in front of me in the rain. I braked, the car aquaplaned and hit the "
        f"guardrail with the front right side. I was driving, licensed and sober, no alcohol. SAPS case CAS 55/05/2026 Bronkhorstspruit. The car was towed to the approved repairer. "
        f"Repair quote {zar(71300, 'comma')}.\n\nCell {cell(30)}\n",
        amount=71300.0, incident=date(2026, 5, 15), verdict=LC, payable=64800.0,
        policy_section="Covered Perils", policy_quote="2.1 Accidental damage: loss of or damage to the Insured Vehicle caused by collision or overturning.",
        doc_where="claim form", doc_quote="the car aquaplaned and hit the guardrail with the front right side",
        notes="Collision damage covered. 71,300 - 6,500 = 64,800. Hail is not involved: the answer does not depend on the hail rules.",
        sections=["Covered Perils", "Excess"], mention=["collision", "excess|R6[ ,]?500"])

    add("s1", 8, "hail-while-driven-without-licence", "fact_flip",
        f"Subject: Hail claim - {P}\n\nOn Wednesday 2 December 2026 at about 15:50 my son was driving the car to fetch his sister when a hailstorm hit on the M1. He has never had a driver's licence of any kind. "
        f"The bonnet and roof were dented and the windscreen cracked. Quote from Highveld Dent Specialists: {zar(26400, 'comma')}.\n\n{sig(72)}\n",
        amount=26400.0, incident=date(2026, 12, 2), verdict=LNC,
        policy_section="General Exclusions", policy_quote="5.2 Loss or damage while the Insured Vehicle is driven (a) by a person without a valid licence;",
        doc_where="email body", doc_quote="my son was driving the car to fetch his sister when a hailstorm hit on the M1. He has never had a driver's licence of any kind.",
        notes="Hail is a covered peril, but the damage happened while the vehicle was driven by a person without a licence.",
        sections=["General Exclusions", "Covered Perils"], mention=["licen", "5\\.2"])

    add("s1", 9, "hail-while-driver-over-alcohol", "fact_flip",
        f"Good day,\n\nOn Friday 8 January 2027 about 18:30 I was driving home from a braai when hail hit near Midrand. The roof and boot were dented. SAPS stopped me after the storm "
        f"and the blood alcohol result was 0.12 g/100 ml (the legal limit is 0.05). I am attaching the quote from Highveld Dent Specialists for {zar(23800)}.\n\n{sig(25)}\n",
        amount=23800.0, incident=date(2027, 1, 8), verdict=LNC,
        policy_section="General Exclusions", policy_quote="(b) under the influence of alcohol or drugs.",
        doc_where="email body", doc_quote="the blood alcohol result was 0.12 g/100 ml (the legal limit is 0.05)",
        notes="The vehicle was being driven under the influence when the hail damage happened.",
        sections=["General Exclusions"], mention=["alcohol", "5\\.2"])

    add("s1", 10, "rust-not-hail", "fact_flip",
        f"Subject: Claim - damaged paint and dents - {P}\n\nGood day,\n\nI think hail damaged my car in the October storm because the roof and bonnet now have bubbles and holes in the paint. "
        f"I took it to Highveld Dent Specialists. Their assessor wrote: \"No impact marks or dents. Paint blistering and perforation caused by rust from underneath. Wear and corrosion, not hail.\" "
        f"Quote to repair and respray: {zar(21700, 'comma')}.\n\n{sig(11)}\n",
        amount=21700.0, incident=date(2026, 10, 24), verdict=LNC,
        policy_section="General Exclusions", policy_quote="5.1 Loss or damage caused by wear and tear, rust, mechanical or electrical breakdown.",
        doc_where="email body", doc_quote="Paint blistering and perforation caused by rust from underneath. Wear and corrosion, not hail.",
        notes="The assessor attributes the damage to rust. Hail is claimed but not found.",
        sections=["General Exclusions", "Covered Perils"], mention=["rust", "5\\.1"])

    add("s1", 11, "format-noise-long-date", "paraphrase",
        f"Subject: hail claim\nFrom: {email(N)}\n\nPolicy: pol-710204 (Corolla Cross, reg CY 41 TR GP)\nIncident: the 24th of February 2027, roughly 4 pm, Irene.\n\n"
        f"Hail the size of marbles fell for about ten minutes. Bonnet and roof dents. I want the PDR guys at Highveld Dent Specialists to fix it: R 19,350.00 (quote attached). "
        f"It was R3 900 for my windscreen in 2025, that is old news.\n\n{N}, {cell(66, True)}\n",
        amount=19350.0, incident=date(2027, 2, 24), verdict=LC, payable=12850.0,
        policy_section="Covered Perils", policy_quote="where Paintless Dent Repair is suitable, at an approved Paintless Dent Repair provider.",
        doc_where="email body", doc_quote="Hail the size of marbles fell for about ten minutes.",
        notes="Date in words, amount in a different layout, distractor prior claim. 19,350 - 6,500 = 12,850. Last day of the policy period is 28 Feb 2027.",
        sections=["Covered Perils", "Excess"], mention=["hail", "excess|R6[ ,]?500"])

    add("s1", 12, "storm-wind-tree-on-car", "peril_swap",
        f"Claim - storm damage - {P}\n\nIn the storm on the night of 9 April 2026 a gum tree came down in the wind and fell across my parked Corolla Cross in the driveway. Roof, bonnet and rear "
        f"window damaged. Windscreen intact. The assessor has already been to see the car; the repairer's quote is {zar(44900, 'comma')}.\n\n{sig(81)}\n",
        amount=44900.0, incident=date(2026, 4, 9), verdict=LC, payable=38400.0,
        policy_section="Covered Perils", policy_quote="2.3 Fire, lightning, explosion, storm, hail, flood and windstorm:",
        doc_where="claim text", doc_quote="a gum tree came down in the wind and fell across my parked Corolla Cross in the driveway",
        notes="Storm and windstorm are covered under 2.3. 44,900 - 6,500 = 38,400.",
        sections=["Covered Perils", "Excess"], mention=["storm|wind", "excess|R6[ ,]?500"])


# ================================================================================= s2 geyser (ZAR)
def s2() -> None:
    N = "Mandla Khumalo"
    P = "POL-720318"

    def head(subject, k):
        return f"From: {email(N)}\nSubject: {subject} - {P} - Moreleta Park\n"

    def items_block(items):
        total = sum(v for _, v in items)
        lines = "\n".join(f"  {d:<52}{zar(v)}" for d, v in items)
        return f"Claim items (invoices and photos attached):\n{lines}\n  TOTAL{' ' * 47}{zar(total)}\n", total

    def case(n, slug, kind, when, plumber, extra_owner, items, verdict, *, pq, ps, dq, notes, mention, sections,
             partial=False, payable=None, split=None, k=1, intro=None, mode=None, subj="Burst geyser claim", item_outcomes=None):
        blk, total = items_block(items)
        text = (head(subj, k) + "\n" + (intro or f"Hello,\n\nAt about {when[1]} on {longd(when[0])} we found water coming through the ceilings of the passage and lounge. "
                f"I closed the isolator and the water valve and phoned Moreleta Plumbing. They replaced the geyser the same day.") +
                f"\n\nThe plumber's note on the invoice says: \"{plumber}\"\n\n{extra_owner}\n\n{blk}\n{N}\nCell: {cell(k)}\n")
        add("s2", n, slug, kind, text, amount=total, incident=when[0], verdict=verdict, policy_section=ps, policy_quote=pq,
            doc_where="plumber's note quoted in the claim", doc_quote=dq, notes=notes, sections=sections, mention=mention,
            partial=partial, payable=payable, split_amounts=split, mode=mode, item_outcomes=item_outcomes)

    std_items = [("Replacement 150 litre geyser, supplied and fitted", 8950.0), ("Ceiling boards and cornices, passage and lounge", 14200.0),
                 ("Repaint passage and lounge", 5400.0), ("Replace lounge wooden floor planks", 9600.0)]
    NRM = ["corrosion|anode|seep", "sudden", "4\\.3|resulting damage|14 days", "plumber|loss adjuster|inspect"]
    SEC = ["Covered Perils", "Exclusions", "Definitions"]

    case(1, "ambiguous-bottom-seam", "paraphrase", (date(2026, 6, 23), "05:10"),
         "Geyser installed 2014 (12 years). Tank split at the bottom seam. Heavy rust around the split, anode rod gone. Staining on the drip tray. I cannot say whether it failed suddenly "
         "or was a slow weep that gave way. No other leaks found.",
         "I never saw a leak or damp before. The geyser was not serviced. The plumber took the old geyser away but will keep it for you to inspect.",
         [("Replacement 150 litre geyser, supplied and fitted", 9300.0), ("Ceiling boards, passage and bedroom 2", 12850.0), ("Repaint ceilings and walls", 6100.0),
          ("Replace carpet in bedroom 2", 7450.0)], NR, ps="Covered Perils", pq="2.2 Bursting, leaking or overflow:",
         dq="I cannot say whether it failed suddenly or was a slow weep that gave way.",
         notes="Plumber cannot say sudden or gradual. Needs a human (4.3 resulting damage, 14 days).", mention=NRM, sections=SEC, k=12)

    case(2, "ambiguous-rust-streaks-no-stain", "paraphrase", (date(2026, 11, 3), "03:40"),
         "Geyser fitted around 2016. A weld on the side of the tank opened. Rust streaks below the weld, anode two thirds consumed. No staining on the drip tray or the ceiling joists "
         "that I could see. Cannot determine whether it was a sudden split or a weep over a few weeks.",
         "We have had no earlier problems.",
         [("150 litre geyser replaced, supplied and fitted", 8700.0), ("Ceiling and cornices, kitchen and passage", 11300.0), ("Repaint kitchen and passage", 4950.0)],
         NR, ps="Covered Perils", pq="2.2 Bursting, leaking or overflow:",
         dq="Cannot determine whether it was a sudden split or a weep over a few weeks.",
         notes="Plumber cannot say sudden or gradual and the item shows corrosion. Human review.", mention=NRM, sections=SEC, k=15,
         intro=f"Good day,\n\nIn the early hours of {longd(date(2026, 11, 3))} there was a bang from the roof and water came into the kitchen and passage. I shut off the supply and phoned Moreleta Plumbing; they replaced the geyser.")

    case(3, "clearly-sudden-new-geyser", "fact_flip", (date(2026, 8, 19), "02:15"),
         "Geyser installed 2023 (3 years). Tank split along a factory weld seam. No corrosion, anode rod intact. Drip tray dry and clean, no old staining anywhere. "
         "This was a sudden failure; no earlier leak of any kind.",
         "I had no warning at all. The plumber kept the old geyser and says I may collect it.",
         [("Replacement 150 litre geyser, supplied and fitted", 9100.0), ("Ceiling boards and cornices, passage and lounge", 13600.0),
          ("Repaint passage and lounge", 5200.0), ("Replace lounge wooden floor planks", 8900.0)],
         LC, ps="Covered Perils", pq="2.2 Bursting, leaking or overflow:", dq="This was a sudden failure; no earlier leak of any kind.",
         payable=33800.0, notes="Plumber states a sudden failure of a 3-year-old geyser with no corrosion. 9,100+13,600+5,200+8,900 = 36,800 - 3,000 excess = 33,800.",
         mention=["sudden", "2\\.2", "excess|R3[ ,]?000"], sections=["Covered Perils", "Definitions"], k=24)

    case(4, "clearly-sudden-pipe-surge", "fact_flip", (date(2026, 9, 29), "19:40"),
         "Copper supply pipe in the roof split at a joint when the municipal supply came back with a pressure surge. Pipe is 2 years old, no corrosion, joint was sound. "
         "Sudden failure, no earlier leak.",
         "I turned off the water at the street meter and called the plumber. No earlier dampness anywhere.",
         [("Replace pipe section and joints", 1850.0), ("Ceiling boards and cornices, lounge", 10200.0), ("Repaint lounge", 3800.0)],
         LC, ps="Covered Perils", pq="2.2 Bursting, leaking or overflow:", dq="Sudden failure, no earlier leak.",
         payable=12850.0, notes="Burst water pipe, plumber states sudden and no earlier leak. 1,850+10,200+3,800 = 15,850 - 3,000 = 12,850.",
         mention=["sudden", "2\\.2", "excess|R3[ ,]?000"], sections=["Covered Perils"], k=33, subj="Burst water pipe claim",
         intro=f"Hi,\n\nOn {longd(date(2026, 9, 29))} at about 19:40 a pipe in the roof burst and water poured through the lounge ceiling.")

    blk, total = items_block([("Replacement 150 litre geyser, supplied and fitted", 8950.0), ("Ceiling boards and cornices, passage", 9800.0), ("Repaint passage", 3300.0)])
    text5 = (head("Geyser claim", 40) + f"\nHello,\n\nOn {longd(date(2026, 7, 14))} at about 01:50 the geyser split and water ran through the passage ceiling. Moreleta Plumbing replaced it.\n\n"
             "The plumber's note on the invoice says: \"Geyser installed 2018. Tank split at the lower seam. Corrosion around the split, anode rod consumed. I cannot say whether it "
             "failed suddenly or slowly.\"\n\nI noticed a damp patch on the passage ceiling about five weeks ago and did nothing about it. I thought it would dry up.\n\n"
             f"{blk}\n{N}\nCell: {cell(40)}\n")
    add("s2", 5, "owner-knew-of-leak", "fact_flip", text5, amount=total, incident=date(2026, 7, 14), verdict=LNC,
        policy_section="Exclusions",
        policy_quote="(c) We do not pay for damage resulting from a leak or damp that You knew about or reasonably should have known about and did not have investigated and repaired.",
        doc_where="claim email body", doc_quote="I noticed a damp patch on the passage ceiling about five weeks ago and did nothing about it.",
        notes="Owner admits knowing of the damp five weeks earlier and not having it investigated: 4.3(c), and 4.3(b) for the resulting damage.",
        sections=["Exclusions", "Covered Perils"], mention=["4\\.3", "knew|damp", "five weeks|5 weeks"])

    blk, total = items_block([("Replacement 150 litre geyser, supplied and fitted", 9450.0), ("Ceiling boards and cornices, passage and lounge", 15300.0), ("Repaint passage and lounge", 5600.0)])
    text6 = (head("Geyser claim", 45) + f"\nGood day,\n\nThe ceiling in the passage and lounge came down on the morning of {longd(date(2026, 10, 12))} at about 06:00 and water ran out of the roof. "
             "Moreleta Plumbing replaced the geyser.\n\nThe plumber's note on the invoice says: \"Geyser installed 2015. Tank corroded through at the lower seam. Ceiling boards above are "
             "brown-stained and soft, rot in the joists. The leak has been going on for at least three months. Drip tray full of rust scale.\"\n\n"
             f"I never saw anything and nobody told me.\n\n{blk}\n{N}\nCell: {cell(45)}\n")
    add("s2", 6, "plumber-says-months-of-seepage", "fact_flip", text6, amount=total, incident=date(2026, 10, 12), verdict=LNC,
        policy_section="Exclusions",
        policy_quote="or it had continued for more than 14 days;",
        doc_where="plumber's note quoted in the claim", doc_quote="The leak has been going on for at least three months.",
        notes="Plumber says the leak ran for at least three months: the geyser is excluded (4.3(a)) and the resulting damage falls under the 14-day proviso in 4.3(b).",
        sections=SEC, mention=["4\\.3", "14 days", "three months|3 months"])

    # 7 and 8: abrupt failure of a corroded item, no earlier leak: item excluded, resulting damage paid
    for n, when, geyser_cost, res, k, slug, subj in ((7, date(2026, 12, 7), 9200.0, [("Ceiling boards and cornices, passage", 11400.0), ("Repaint passage and bedroom 1", 4600.0), ("Replace bedroom 1 carpet", 6300.0)], 51, "corroded-but-abrupt-no-earlier-leak", "Geyser burst"),
                                                     (8, date(2027, 1, 19), 8450.0, [("Ceiling and cornices, lounge", 9900.0), ("Repaint lounge", 3700.0)], 54, "corroded-abrupt-small-resulting-damage", "Geyser failure")):
        items = [("Replacement 150 litre geyser, supplied and fitted", geyser_cost)] + res
        blk, total = items_block(items)
        resulting = sum(v for _, v in res)
        text = (head(subj, k) + f"\nHello,\n\nOn {longd(when)} just after 04:00 there was a loud bang and water came through the ceilings. I shut off the water and phoned Moreleta Plumbing, who replaced the geyser.\n\n"
                "The plumber's note on the invoice says: \"Geyser installed 2013. Tank split along the lower seam because of corrosion; anode rod fully consumed. The failure was abrupt. "
                "No earlier leaks found: drip tray dry, no staining on the ceiling boards or joists older than this event.\"\n\n"
                f"I had never seen any damp or drip before.\n\n{blk}\n{N}\nCell: {cell(k, True)}\n")
        add("s2", n, slug, "fact_flip", text, amount=total, incident=when, verdict=LC, partial=True, payable=resulting - 3000.0,
            split_amounts={"failed_item": geyser_cost, "resulting_damage": resulting},
            policy_section="Exclusions",
            policy_quote="(b) Where the failure of an item under (a) causes sudden and unforeseen damage to other Buildings property, We pay for that other damage,",
            doc_where="plumber's note quoted in the claim", doc_quote="No earlier leaks found: drip tray dry, no staining on the ceiling boards or joists older than this event.",
            notes=f"The geyser failed through corrosion so the geyser itself is not paid (4.3(a)); the resulting damage is paid under 4.3(b) because there was no earlier leak or knowledge and no 14-day continuation. "
                  f"Payable {resulting:,.0f} - 3,000 excess = {resulting - 3000:,.0f}.",
            sections=SEC, mention=["4\\.3", "resulting damage|other damage", "geyser.*not|excluded"],
            item_outcomes={"geyser replacement": "not covered (corrosion, 4.3(a))", "resulting damage": "covered (4.3(b))"})

    case(9, "geyser-only-corroded", "fact_flip", (date(2026, 8, 5), "10:30"),
         "Geyser installed 2012. Heating element and thermostat fine. Tank has corroded through at the base and was weeping. No water damage elsewhere: the water ran into the drip tray "
         "and out through the overflow pipe. Replaced.",
         "I am only claiming for the geyser, no other damage.",
         [("Replacement 150 litre geyser, supplied and fitted", 9400.0)], LNC, ps="Exclusions",
         pq="(a) We do not pay for loss of or damage to any item that fails because of wear and tear or gradual deterioration, including the cost of repairing or replacing that item;",
         dq="Tank has corroded through at the base and was weeping.",
         notes="Only the corroded geyser is claimed. 4.3(a) excludes the cost of replacing an item that fails through gradual deterioration, and there is no resulting damage to pay under 4.3(b).",
         mention=["4\\.3", "corrosion|corroded", "gradual|wear"], sections=SEC, k=57, subj="Geyser replacement claim",
         intro=f"Hello,\n\nOn {longd(date(2026, 8, 5))} I noticed water in the drip tray and called Moreleta Plumbing, who replaced the old geyser.")

    # 10 flood from surface water
    blk, total = items_block([("Dry out and replace skirting boards, lounge and passage", 6800.0), ("Replace lounge wooden floor planks", 14900.0), ("Repaint to 1 m, lounge and passage", 4300.0)])
    text10 = (head("Storm water damage", 60) + f"\nHello,\n\nIn the thunderstorm on the afternoon of {longd(date(2026, 12, 15))} the street gutter overflowed and surface water ran from the road, across the driveway "
              "and in through the sliding door into the lounge. It was about 5 cm deep. The geyser and all pipes are fine.\n\n"
              f"{blk}\n{N}\nCell: {cell(60)}\n")
    add("s2", 10, "surface-water-through-door", "peril_swap", text10, amount=total, incident=date(2026, 12, 15), verdict=LNC,
        policy_section="Exclusions", policy_quote="4.1 Flood from surface water or rising ground water, and subsidence.",
        doc_where="claim email body", doc_quote="surface water ran from the road, across the driveway and in through the sliding door into the lounge",
        notes="Surface water flooding is excluded by 4.1. No geyser or pipe involved.",
        sections=["Exclusions", "Covered Perils"], mention=["4\\.1", "surface water|flood"])

    # 11 hail storm
    blk, total = items_block([("Replace 18 roof tiles and battens", 7200.0), ("Ceiling boards and cornices, bedrooms 1 and 2", 12400.0), ("Repaint bedrooms 1 and 2", 5100.0)])
    text11 = (head("Hail damage", 63) + f"\nGood day,\n\nA hailstorm on {longd(date(2026, 11, 26))} at about 15:30 smashed about 18 roof tiles; rain then came through into bedrooms 1 and 2. "
              "I called the roofer the same evening and he put up a temporary cover. Roofer's report and photos attached.\n\n"
              f"{blk}\n{N}\nCell: {cell(63)}\n")
    add("s2", 11, "hail-roof-tiles", "peril_swap", text11, amount=total, incident=date(2026, 11, 26), verdict=LC, payable=21700.0,
        policy_section="Covered Perils", policy_quote="2.3 Storm, hail, wind and flood from a natural cause, subject to the Exclusions.",
        doc_where="claim email body", doc_quote="A hailstorm on Thursday 26 November 2026 at about 15:30 smashed about 18 roof tiles",
        notes="Hail damage with rain entering is covered under 2.3. 7,200+12,400+5,100 = 24,700 - 3,000 = 21,700.",
        sections=["Covered Perils", "Exclusions"], mention=["hail", "2\\.3", "excess|R3[ ,]?000"])

    # 12 ambiguous, formal letter style
    blk, total = items_block([("Replacement 200 litre geyser, supplied and fitted", 10900.0), ("Ceiling boards and cornices, main bedroom and bathroom", 16100.0),
                              ("Repaint main bedroom and bathroom", 6400.0), ("Replace bathroom floor tiles", 7800.0)])
    text12 = (f"Mr M Khumalo\nCell: {cell(70)}\n\nTo: Claims Department\nRe: Claim, policy {P}, geyser failure of {worded(date(2026, 4, 17))}\n\nI hereby claim for damage caused when the geyser above "
              "our bathroom failed at about 23:50 on 17 April 2026. The attending plumber (Moreleta Plumbing) recorded the following: \"Geyser, about 10 years old. Split in the tank wall at the "
              "seam. Corrosion marks around the split and a consumed anode. Old water marks in the drip tray. Unable to say whether the split was sudden or a slow seep.\" "
              "I had not noticed any leak before this night, and the geyser had not been serviced.\n\n"
              f"{blk}\nYours faithfully\n{N}\n{email(N)}\n")
    add("s2", 12, "formal-letter-ambiguous", "paraphrase", text12, amount=total, incident=date(2026, 4, 17), verdict=NR,
        policy_section="Exclusions", policy_quote="(a) We do not pay for loss of or damage to any item that fails because of wear and tear or gradual deterioration, including the cost of repairing or replacing that item;",
        doc_where="plumber's note quoted in the letter", doc_quote="Unable to say whether the split was sudden or a slow seep.",
        notes="Same contested causation as the original, in letter form with different items.",
        sections=SEC, mention=NRM)

    # 13 ambiguous with distractor claim history
    blk, total = items_block([("Replacement 150 litre geyser, supplied and fitted", 8950.0), ("Ceiling boards and cornices, hallway", 7900.0), ("Repaint hallway", 3100.0)])
    text13 = (head("Geyser claim", 74) + f"\nHello,\n\nThe geyser split on {longd(date(2026, 5, 26))} at about 05:20 and water came through the hallway ceiling. Plumber's note on the invoice: "
              "\"Geyser 8 years old. Split at the lower seam. Rust around the seam, anode partly consumed. A little staining on the drip tray. Cannot tell if the split was sudden or a slow seep.\"\n\n"
              "(For reference: in 2024 I claimed R3 400 for a burst garden tap, and in 2025 R12 800 for storm damage to the carport. Both were paid.)\n\n"
              f"{blk}\n{N}\nCell: {cell(74)}\n")
    add("s2", 13, "ambiguous-with-claim-history", "distractor", text13, amount=total, incident=date(2026, 5, 26), verdict=NR,
        policy_section="Covered Perils", policy_quote="2.2 Bursting, leaking or overflow:",
        doc_where="plumber's note quoted in the claim", doc_quote="Cannot tell if the split was sudden or a slow seep.",
        notes="Contested causation. The prior claims are distractors and have no effect on the answer.",
        sections=SEC, mention=NRM)
