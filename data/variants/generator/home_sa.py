"""South African home scenarios s4 (theft), s6 (surge), s8 (burglary), s10 (solar and wording date)."""
from __future__ import annotations

from datetime import date

from common import add, att, bank, cell, dmy, email, longd, worded, zar

LC, NR, LNC = "LIKELY COVERED", "NEEDS REVIEW", "LIKELY NOT COVERED"


# ======================================================================================= s4 theft
def s4() -> None:
    N = "Ayesha Patel"
    P = "POL-740562"
    EXC = 2500.0
    Q62 = "6.2 We pay for theft only if there is visible evidence of forcible and violent entry to or exit from the Home."
    QSC3 = "Special Condition 3: Theft of contents is covered when the Home is Occupied, or when the Home is Unoccupied for less than 24 consecutive hours, without the requirement for visible evidence of forced entry."
    SEC_NR = ["Theft", "Schedule", "Definitions"]
    MEN_NR = ["6\\.2", "Special Condition 3|Schedule", "forced entry|forcible", "conflict|contradict|inconsistent"]

    def claim(when, away, entry, items, empty, k, saps, notified="I notified you on the Sunday morning.", extra="", subject=None):
        total = sum(v for _, v in items)
        its = ", ".join(f"{d} (R{int(v):,})".replace(",", " ") for d, v in items)
        return (f"Subject: {subject or 'Theft claim'} - {P} - {worded(when)}\n\nHi,\n\nI am claiming for items stolen from my house on {longd(when)}. {away} {entry}\n\n"
                f"Taken: {its}.\nTotal: {zar(total, 'sp0')}.\n\nSAPS case number: {saps}. {notified} {extra}\n{empty}\n\n{N}\nCell {cell(k, True)}\n{email(N)}\n"), total

    ITEMS = [("laptop", 16500.0), ("55 inch television", 11200.0), ("a handbag with jewellery", 7300.0)]

    t, tot = claim(date(2026, 11, 21), "We left at 08:00 for my niece's christening in Hartbeespoort and got back at 14:30.",
                   "The bedroom window latch was open and the window was ajar. There is no broken glass, no damaged frame and no marks. The police officer said the window was probably not latched properly.",
                   [("laptop", 14800.0), ("tablet", 5200.0), ("handbag and watch", 9600.0)], "The house was empty for about 6 hours.", 130, "CAS 262/11/2026 Brooklyn")
    add("s4", 1, "window-ajar-empty-6-5-hours", "paraphrase", t, amount=tot, incident=date(2026, 11, 21), verdict=NR,
        policy_section="Theft 6.2 and Schedule Special Condition 3", policy_quote=QSC3, extra_policy_quotes=[Q62],
        doc_where="claim body", doc_quote="There is no broken glass, no damaged frame and no marks.",
        notes="No forced entry. Empty about 6.5 hours (under 24). 6.2 requires forced entry, Special Condition 3 waives it. The clauses conflict: needs review.",
        sections=SEC_NR, mention=MEN_NR)

    t, tot = claim(date(2027, 1, 26), "We were all at home asleep. At about 02:30 my husband heard a noise and found the back door standing open when he got up in the morning.",
                   "There was no damage to the door, the lock or the frame. A television, a laptop and my handbag were gone from the lounge.",
                   ITEMS, "Nobody was away from the house: the family was at home all night.", 131, "CAS 14/01/2027 Brooklyn (reported 07:10)", extra="No one else has a key.")
    add("s4", 2, "occupied-asleep-back-door-open-no-damage", "paraphrase", t, amount=tot, incident=date(2027, 1, 26), verdict=NR,
        policy_section="Theft 6.2 and Schedule Special Condition 3", policy_quote=QSC3, extra_policy_quotes=[Q62],
        doc_where="claim body", doc_quote="There was no damage to the door, the lock or the frame.",
        notes="Home occupied: Special Condition 3 says no forced entry evidence is needed, 6.2 says it is always needed. Conflict.",
        sections=SEC_NR, mention=MEN_NR)

    t, tot = claim(date(2026, 12, 12), "We left on Friday 11 December at 17:30 for a dinner and overnight stay at my mother's in Centurion and got back on Saturday at 16:30.",
                   "The garage side door was unlocked and open. There is no damage to the lock or door, and no tools or marks.",
                   [("camera and two lenses", 18400.0), ("sound bar", 4900.0), ("handbag", 5800.0)], "So the house was empty for about 23 hours.", 132, "CAS 330/12/2026 Brooklyn")
    add("s4", 3, "empty-23-hours-no-damage", "boundary", t, amount=tot, incident=date(2026, 12, 12), verdict=NR,
        policy_section="Schedule Special Condition 3 and Definitions", policy_quote=QSC3, extra_policy_quotes=[Q62],
        doc_where="claim body", doc_quote="So the house was empty for about 23 hours.",
        notes="23 hours is under 24, so Special Condition 3 applies on its face and waives the forced-entry requirement of 6.2. Conflict.",
        sections=SEC_NR, mention=MEN_NR)

    t, tot = claim(date(2026, 10, 24), "We left at 10:00 for a family wedding in Rustenburg and got back at 16:20.",
                   "The sliding door in the lounge has been prised off its track: the frame is bent and there are fresh pry marks and splinters. The police officer confirmed forced entry.",
                   ITEMS, "The house was empty for about 6 hours.", 133, "CAS 275/10/2026 Brooklyn (reported 17:05)")
    add("s4", 4, "forced-entry-visible-empty-6-hours", "fact_flip", t, amount=tot, incident=date(2026, 10, 24), verdict=LC, payable=tot - EXC,
        policy_section="Theft 6.2", policy_quote=Q62, doc_where="claim body",
        doc_quote="the frame is bent and there are fresh pry marks and splinters.",
        notes="Same facts as the original but with visible forcible entry. 6.2 is satisfied directly, so there is no conflict. 35,000 - 2,500 = 32,500.",
        sections=["Theft"], mention=["6\\.2", "forced|pry"])

    t, tot = claim(date(2026, 12, 20), "We left on Friday 18 December at 14:00 for a long weekend at Sun City and got back on Sunday 20 December at 20:00 (54 hours later).",
                   "The kitchen window had been smashed and the burglar bar bent open. Glass on the floor inside. Police photographed the damage.",
                   [("television", 12900.0), ("laptop", 15400.0), ("handbag with jewellery", 9300.0)], "The house was empty for 54 hours.", 134, "CAS 61/12/2026 Brooklyn")
    add("s4", 5, "forced-entry-visible-empty-54-hours", "fact_flip", t, amount=tot, incident=date(2026, 12, 20), verdict=LC, payable=tot - EXC,
        policy_section="Theft 6.2", policy_quote=Q62, doc_where="claim body", doc_quote="The kitchen window had been smashed and the burglar bar bent open.",
        notes="The home was Unoccupied, so Special Condition 3 does not apply, but 6.2 is met by visible forcible entry. 37,600 - 2,500 = 35,100.",
        sections=["Theft", "Definitions"], mention=["6\\.2", "forced|smashed"])

    t, tot = claim(date(2027, 2, 14), "We left on Friday 12 February at 18:00 for a weekend in Durban and got back on Sunday 14 February at 22:00 (52 hours later).",
                   "The front door was closed but not locked. There is no damage to the door, lock or windows, and no marks anywhere. The officer could not find any sign of forced entry.",
                   ITEMS, "The house was empty for 52 hours.", 135, "CAS 21/02/2027 Brooklyn")
    add("s4", 6, "no-forced-entry-empty-52-hours", "fact_flip", t, amount=tot, incident=date(2027, 2, 14), verdict=LNC,
        policy_section="Theft 6.2, Definitions", policy_quote=Q62, extra_policy_quotes=['"Unoccupied" means that no person lives in or is present in the Home for more than 24 consecutive hours.'],
        doc_where="claim body", doc_quote="The officer could not find any sign of forced entry.",
        notes="Empty for 52 hours, so Special Condition 3 (less than 24 hours, or occupied) does not apply. 6.2 needs forced entry and there is none.",
        sections=SEC_NR, mention=["6\\.2", "52 hours|24", "forced entry"])

    t, tot = claim(date(2026, 9, 18), "We left at 09:00 and got back at 15:30.",
                   "No damage to the doors or windows. Our domestic worker Ms Dlamini, who has a key and works for us on weekdays, told the police that she took the laptop, the television and my handbag. She was arrested.",
                   ITEMS, "The house was empty for about 6 hours.", 136, "CAS 118/09/2026 Brooklyn")
    add("s4", 7, "domestic-worker-with-key-admits", "fact_flip", t, amount=tot, incident=date(2026, 9, 18), verdict=LNC,
        policy_section="Exclusions 7.2", policy_quote="7.2 Theft by any person lawfully in the Home, or by a member of Your household.",
        doc_where="claim body", doc_quote="Our domestic worker Ms Dlamini, who has a key and works for us on weekdays, told the police that she took the laptop",
        notes="The thief was lawfully in the Home. 7.2 excludes the theft, so the forced-entry conflict never decides the claim.",
        sections=["Exclusions", "Theft"], mention=["7\\.2", "lawfully"])

    t, tot = claim(date(2027, 3, 3), "We left at 07:30 for work and school and came back at 17:40.",
                   "There is no damage anywhere. My 19-year-old son, who lives with us, has admitted that he sold the television and the laptop and took my handbag to pay a debt.",
                   ITEMS, "The house was empty for about 10 hours.", 137, "CAS 70/03/2027 Brooklyn")
    add("s4", 8, "son-in-household-took-items", "fact_flip", t, amount=tot, incident=date(2027, 3, 3), verdict=LNC,
        policy_section="Exclusions 7.2", policy_quote="7.2 Theft by any person lawfully in the Home, or by a member of Your household.",
        doc_where="claim body", doc_quote="My 19-year-old son, who lives with us, has admitted that he sold the television and the laptop",
        notes="Theft by a member of the household is excluded by 7.2.", sections=["Exclusions", "Theft"], mention=["7\\.2", "household"])

    # 9 cash cap
    its = [("television", 11200.0), ("laptop", 14800.0), ("cash", 7500.0)]
    t, tot = claim(date(2026, 11, 7), "We left at 09:00 for a funeral and got back at 18:10.",
                   "The back door was kicked in: the frame is splintered and the lock is torn out. Police photographs are attached.", its, "The house was empty for about 9 hours.", 138, "CAS 188/11/2026 Brooklyn")
    add("s4", 9, "forced-entry-cash-above-cap", "arithmetic", t, amount=tot, incident=date(2026, 11, 7), verdict=LC, partial=True, payable=26000.0,
        policy_section="Theft 6.3", policy_quote="6.3 Cash is limited to R2,500.", doc_where="claim body", doc_quote="cash (R7 500)",
        notes="Forced entry is visible so the theft is covered. Cash is capped at R2,500. 11,200 + 14,800 + 2,500 = 28,500 - 2,500 excess = 26,000.",
        sections=["Theft", "Schedule"], mention=["6\\.3", "2,?500", "cash"], item_outcomes={"cash": "covered up to R2,500 (R5,000 not covered)"})

    # 10 jewellery cap
    its = [("television", 9900.0), ("jewellery and watches (none specified in the Schedule)", 38000.0)]
    t, tot = claim(date(2027, 2, 6), "We left at 08:30 for work and came back at 17:15.",
                   "The kitchen window was forced open: the catch is broken and the frame is damaged. Police photographed it.", its, "The house was empty for about 9 hours.", 139, "CAS 33/02/2027 Brooklyn")
    add("s4", 10, "forced-entry-jewellery-above-cap", "arithmetic", t, amount=tot, incident=date(2027, 2, 6), verdict=LC, partial=True, payable=32400.0,
        policy_section="Theft 6.3", policy_quote="Jewellery, watches and furs are limited to R25,000 in total unless specified in the Schedule.",
        doc_where="claim body", doc_quote="jewellery and watches (none specified in the Schedule) (R38 000)",
        notes="Jewellery and watches are limited to R25,000 in total. 9,900 + 25,000 = 34,900 - 2,500 = 32,400.",
        sections=["Theft", "Schedule"], mention=["6\\.3", "25,?000", "jewellery"], item_outcomes={"jewellery and watches": "covered up to R25,000 (R13,000 not covered)"})

    # 11 plain forced entry with some cash under cap
    its = [("television", 11200.0), ("laptop", 16500.0), ("cash", 1800.0)]
    t, tot = claim(date(2026, 8, 22), "We left at 11:00 for lunch with friends and were back at 15:45.",
                   "The front security gate was cut with a grinder and the front door kicked open. Police and a locksmith both took photographs.", its, "The house was empty for about 5 hours.", 140, "CAS 205/08/2026 Brooklyn", subject="Burglary claim")
    add("s4", 11, "forced-entry-cash-under-cap", "paraphrase", t, amount=tot, incident=date(2026, 8, 22), verdict=LC, payable=tot - EXC,
        policy_section="Theft 6.2", policy_quote=Q62, doc_where="claim body", doc_quote="The front security gate was cut with a grinder and the front door kicked open.",
        notes="Visible forced entry, cash R1,800 is under the R2,500 cap. 29,500 - 2,500 = 27,000.", sections=["Theft"], mention=["6\\.2", "forced"])

    t, tot = claim(date(2026, 10, 31), "We left at 12:00 for a children's party at the school hall and got back at 16:00.",
                   "The garden gate was standing open and the sliding door was closed but not locked. No damage, no marks, nothing broken. A neighbour says she saw nobody.",
                   [("laptop", 17200.0), ("games console", 6400.0), ("handbag", 4900.0)], "The house was empty for about 4 hours.", 141, "CAS 1/11/2026 Brooklyn", notified="I notified you on Monday morning.")
    add("s4", 12, "empty-4-hours-door-closed-not-locked", "paraphrase", t, amount=tot, incident=date(2026, 10, 31), verdict=NR,
        policy_section="Theft 6.2 and Schedule Special Condition 3", policy_quote=QSC3, extra_policy_quotes=[Q62],
        doc_where="claim body", doc_quote="No damage, no marks, nothing broken.",
        notes="No forced entry, empty four hours. Same clause conflict as the original.", sections=SEC_NR, mention=MEN_NR)

    t, tot = claim(date(2027, 1, 9), "I was at work and my husband took the children to his parents; the house was empty from 08:15 to 17:50.",
                   "A neighbour's camera shows a man at our door at 11:20 but he does not appear to force anything and the door lock shows no damage. Everything of value in the study is gone. The officer said it looked as if the door had not been locked.",
                   [("laptop", 13300.0), ("television", 9800.0), ("jewellery box", 11900.0)], "The house was empty for about 9 and a half hours.", 142, "CAS 12/01/2027 Brooklyn")
    add("s4", 13, "neighbour-camera-no-visible-forcing", "distractor", t, amount=tot, incident=date(2027, 1, 9), verdict=NR,
        policy_section="Theft 6.2 and Schedule Special Condition 3", policy_quote=QSC3, extra_policy_quotes=[Q62],
        doc_where="claim body", doc_quote="the door lock shows no damage",
        notes="A neighbour's camera does not change anything: no visible forcible entry and empty under 24 hours. Conflict.", sections=SEC_NR, mention=MEN_NR)

    t, tot = claim(date(2026, 9, 5), "We left at 13:00 for a braai at my brother's and got back at 20:30.",
                   "The thieves came in through the unlocked lounge door but left through the garage: they smashed the garage's burglar gate from the inside to push our trolley out, so the gate and the lock are destroyed.",
                   [("television", 11200.0), ("laptop", 16500.0), ("handbag with jewellery", 7300.0)], "The house was empty for about 7 hours.", 143, "CAS 90/09/2026 Brooklyn")
    add("s4", 14, "visible-forced-exit-not-entry", "fact_flip", t, amount=tot, incident=date(2026, 9, 5), verdict=LC, payable=tot - EXC,
        policy_section="Theft 6.2", policy_quote=Q62, doc_where="claim body", doc_quote="they smashed the garage's burglar gate from the inside",
        notes="6.2 accepts visible evidence of forcible entry or exit. The forced exit through the garage gate satisfies it. 35,000 - 2,500 = 32,500.",
        sections=["Theft"], mention=["6\\.2", "exit"])


# ====================================================================================== s6 surge
def s6() -> None:
    N = "Zanele Ndlovu"
    P = "POL-760827"
    EXC = 1500.0
    SEC = ["Power Surge Extension", "Schedule"]
    Q31 = "3.1 We cover physical damage to electrical and electronic appliances caused by a power surge or power dip, including a surge on restoration of supply after an interruption, provided that the appliance was connected to a surge protection device at the time."
    Q32 = '3.2 A "surge protection device" is a plug-in surge protector or a whole-house surge arrester installed by a registered electrician.'
    Q33 = "3.3 We do not pay for the interruption of supply itself, for loss of food or other perishable goods, or for appliances that were not connected to a surge protection device."

    def lines(items):
        return "\n".join(f" {d:<40}{zar(v)}" for d, v in items)

    def claim(head, story, elec, items, k, sign_extra=""):
        total = sum(v for _, v in items)
        return (f"{head}\n\n{story}\n\nElectrician's report ({elec[0]}): \"{elec[1]}\"\n\nClaim:\n{lines(items)}\n Total{' ' * 35}{zar(total)}\n\nZanele Ndlovu, cell {cell(k)}{sign_extra}\n"), total

    D1 = date(2026, 10, 19)
    t, tot = claim(f"Claim: damage from power surge on {dmy(D1)} - policy {P}",
                   "On Monday 19/10/2026 around 18:10 the power went off for two hours after a substation fault. When it came back there was a bang from the kitchen. Afterwards the fridge-freezer compressor relay, the TV mainboard and the microwave would not work. "
                   "We lost the food in the freezer. The fridge and the TV are each connected to plug-in surge protectors (photos and receipt attached). The microwave was plugged directly into the wall socket.",
                   ("Mr Sibiya, 21/10/2026", "A surge on restoration damaged the fridge compressor relay, the TV mainboard and the microwave's control board. The two plug-in protectors in the kitchen and lounge show scorch marks and tripped. The microwave was not connected to a protector."),
                   [("Fridge-freezer compressor relay", 4900.0), ("TV mainboard", 5100.0), ("Microwave control board", 1800.0), ("Food spoilage", 1950.0)], 170)
    add("s6", 1, "fridge-tv-protected-microwave-not", "paraphrase", t, amount=tot, incident=D1, verdict=LC, partial=True, payable=8500.0,
        policy_section="Power Surge Extension 3.3", policy_quote=Q33, extra_policy_quotes=[Q31],
        doc_where="electrician's report quoted in the claim", doc_quote="The microwave was not connected to a protector.",
        notes="Fridge and TV were on plug-in protectors and are covered (4,900 + 5,100 = 10,000). The microwave was not protected and food is excluded. 10,000 - 1,500 = 8,500.",
        sections=SEC, mention=["microwave", "surge protect", "food|perishable", "3\\.3"],
        item_outcomes={"fridge compressor relay": "covered", "tv mainboard": "covered", "microwave": "not covered (no surge protector)", "food": "not covered (perishables)"})

    D2 = date(2026, 12, 8)
    t, tot = claim(f"Claim for surge damage - {P}",
                   "On the evening of 8 December 2026 the lights flickered and the power dropped out for about an hour. When it was restored the fridge, the router and the TV all stopped working. Each of the three is plugged into one of the plug-in surge protectors I bought in March (receipt and photos attached).",
                   ("Mr Sibiya, 10/12/2026", "Surge on restoration damaged the fridge compressor relay, the router power supply and the TV power board. All three appliances were connected to plug-in surge protectors; both protectors tripped."),
                   [("Fridge-freezer compressor relay", 5300.0), ("Router power supply", 1450.0), ("TV power board", 3900.0)], 171)
    add("s6", 2, "all-three-protected-no-food", "fact_flip", t, amount=tot, incident=D2, verdict=LC, payable=9150.0,
        policy_section="Power Surge Extension 3.1", policy_quote=Q31, doc_where="electrician's report quoted in the claim",
        doc_quote="All three appliances were connected to plug-in surge protectors; both protectors tripped.",
        notes="All appliances were protected and no food or other excluded item is claimed, so the claim is paid in full less the excess: 10,650 - 1,500 = 9,150. Not a partial settlement.",
        sections=SEC, mention=["surge protect", "3\\.1", "excess|1,?500"])

    D3 = date(2027, 1, 12)
    t, tot = claim(f"Surge claim - {P} - {dmy(D3)}",
                   "On 12/01/2027 at about 16:40 there was a power cut and when the power came back the fridge compressor relay, the washing machine control board and the router burned out. I lost the food as well. "
                   "I do not own any surge protectors. All three were plugged straight into wall sockets.",
                   ("Mr Sibiya, 14/01/2027", "Surge on restoration damaged the fridge compressor relay, the washing machine control board and the router power supply. None of the three was connected to a surge protector; all were plugged directly into wall sockets."),
                   [("Fridge-freezer compressor relay", 6850.0), ("Washing machine control board", 3200.0), ("Router replacement", 1450.0), ("Food spoilage", 2300.0)], 172)
    add("s6", 3, "none-protected", "fact_flip", t, amount=tot, incident=D3, verdict=LNC,
        policy_section="Power Surge Extension 3.1 and 3.3", policy_quote=Q33, extra_policy_quotes=[Q31],
        doc_where="electrician's report quoted in the claim", doc_quote="None of the three was connected to a surge protector; all were plugged directly into wall sockets.",
        notes="Genuine surge damage, but nothing was connected to a surge protection device and food is excluded.", sections=SEC, mention=["surge protect", "3\\.3", "food|perishable"])

    D4 = date(2026, 11, 16)
    t, tot = claim(f"Claim - power surge, {dmy(D4)} - {P}",
                   "On 16/11/2026 a storm knocked the power out in Rynfield. When it was restored the washing machine and the TV died. Both were plugged into multiplug extension leads (the strips with several sockets) which I thought were surge protectors. Photos of the strips attached.",
                   ("Mr Sibiya, 18/11/2026", "Surge on restoration damaged the washing machine control board and the TV mainboard. Both were plugged into ordinary multiplug extension leads. These have no surge protection (no surge protection rating or circuit)."),
                   [("Washing machine control board", 3200.0), ("TV mainboard", 4700.0)], 173)
    add("s6", 4, "multiplug-extension-is-not-a-protector", "fact_flip", t, amount=tot, incident=D4, verdict=LNC,
        policy_section="Power Surge Extension 3.2", policy_quote=Q32, extra_policy_quotes=[Q33],
        doc_where="electrician's report quoted in the claim", doc_quote="These have no surge protection (no surge protection rating or circuit).",
        notes="An ordinary multiplug extension is not a surge protection device under 3.2.", sections=SEC, mention=["3\\.2", "extension|multiplug", "surge protect"])

    D5 = date(2026, 9, 28)
    t, tot = claim(f"Surge damage claim, policy {P}",
                   "On 28 September 2026 at about 19:15 there was a loud bang when the power came back after a municipal outage. The fridge compressor, the washing machine and the router no longer work. "
                   "A whole-house surge arrester was installed at our distribution board in 2025 by a registered electrician (certificate of compliance attached). The appliances are plugged into the ordinary wall sockets.",
                   ("Mr Sibiya, 30/09/2026", "Surge on restoration damaged the fridge compressor relay, the washing machine control board and the router power supply. The whole-house surge arrester at the DB board has tripped."),
                   [("Fridge-freezer compressor relay", 6850.0), ("Washing machine control board", 3200.0), ("Router replacement", 1450.0)], 174)
    add("s6", 5, "whole-house-arrester-by-registered-electrician", "fact_flip", t, amount=tot, incident=D5, verdict=LC, payable=10000.0,
        policy_section="Power Surge Extension 3.2", policy_quote=Q32, doc_where="claim body",
        doc_quote="A whole-house surge arrester was installed at our distribution board in 2025 by a registered electrician (certificate of compliance attached).",
        notes="A whole-house arrester installed by a registered electrician is a surge protection device, so appliances in wall sockets are protected. 11,500 - 1,500 = 10,000 (within the R12,000 limit).",
        sections=SEC, mention=["3\\.2", "whole-house|arrester", "registered electrician"])

    D6 = date(2026, 8, 2)
    t, tot = claim(f"Claim: surge on {dmy(D6)}, {P}",
                   "On 02/08/2026 the power tripped and surged back at about 20:00. The fridge compressor and the washing machine board are dead. In June I fitted a surge arrester in the distribution board myself from a hardware store; I am not an electrician and no one inspected it. "
                   "Both appliances are plugged into the wall sockets.",
                   ("Mr Sibiya, 04/08/2026", "Surge on restoration damaged the fridge compressor relay and the washing machine control board. A surge arrester was fitted in the DB board by the owner herself, not by an electrician. No plug-in protectors in use."),
                   [("Fridge-freezer compressor relay", 6850.0), ("Washing machine control board", 3200.0)], 175)
    add("s6", 6, "self-fitted-arrester-not-by-electrician", "fact_flip", t, amount=tot, incident=D6, verdict=LNC,
        policy_section="Power Surge Extension 3.2", policy_quote=Q32, extra_policy_quotes=[Q33],
        doc_where="claim body", doc_quote="I fitted a surge arrester in the distribution board myself from a hardware store; I am not an electrician and no one inspected it.",
        notes="A whole-house arrester qualifies only when installed by a registered electrician. This one was self-fitted, and no plug-in protector was used.",
        sections=SEC, mention=["3\\.2", "registered electrician", "surge protect"])

    D7 = date(2026, 6, 17)
    t, tot = claim(f"Claim: fridge compressor - {P}",
                   "On 17 June 2026 my fridge-freezer stopped cooling. There had been no power cut or storm. The fridge is plugged into a plug-in surge protector that did not trip.",
                   ("Mr Sibiya, 18/06/2026", "No evidence of a power surge or dip: the protector has not tripped and shows no marks. Compressor motor winding burnt out through age and wear (fridge is 15 years old)."),
                   [("Fridge-freezer compressor replacement", 6850.0)], 176)
    add("s6", 7, "compressor-burnt-out-no-surge", "fact_flip", t, amount=tot, incident=D7, verdict=LNC,
        policy_section="Exclusions 7.1", policy_quote="7.1 Wear and tear, mechanical or electrical breakdown not caused by a power surge.",
        doc_where="electrician's report quoted in the claim", doc_quote="No evidence of a power surge or dip",
        notes="The appliance was protected, but it failed through age, not a surge: excluded by 7.1.", sections=["Exclusions", "Power Surge Extension"], mention=["7\\.1", "wear", "no.*surge"])

    D8 = date(2027, 2, 10)
    t, tot = claim(f"Power surge claim {P} (lightning)",
                   "During a lightning storm on the afternoon of 10 February 2027 the power went off and came back with a bang. The fridge compressor, the decoder and the dishwasher control board no longer work. We lost freezer food too. "
                   "The fridge and decoder are on plug-in protectors (photos attached). The dishwasher is plugged directly into the wall.",
                   ("Mr Sibiya, 12/02/2027", "Surge on restoration damaged the fridge compressor relay, the decoder power supply and the dishwasher control board. The fridge and decoder were connected to plug-in protectors. The dishwasher was plugged directly into the wall socket."),
                   [("Fridge-freezer compressor relay", 5900.0), ("Decoder power supply", 1200.0), ("Dishwasher control board", 4300.0), ("Food spoilage", 1750.0)], 177)
    add("s6", 8, "lightning-storm-dishwasher-unprotected", "paraphrase", t, amount=tot, incident=D8, verdict=LC, partial=True, payable=5600.0,
        policy_section="Power Surge Extension 3.3", policy_quote=Q33, doc_where="electrician's report quoted in the claim",
        doc_quote="The dishwasher was plugged directly into the wall socket.",
        notes="Fridge (5,900) and decoder (1,200) are protected: 7,100 - 1,500 = 5,600. Dishwasher and food are not covered.",
        sections=SEC, mention=["dishwasher", "surge protect", "food|perishable", "3\\.3"],
        item_outcomes={"fridge": "covered", "decoder": "covered", "dishwasher": "not covered (no surge protector)", "food": "not covered (perishables)"})

    D9 = date(2026, 9, 7)
    t, tot = claim(f"Claim: surge damage to laptop, {P}",
                   "On 07/09/2026 the power came back with a spike. My laptop was charging through a plug-in surge protector, and it will not switch on. The technician repaired the board and then recovered the data from the hard drive.",
                   ("Technician, 09/09/2026", "Surge damaged the laptop motherboard and power circuit. Laptop was connected to a plug-in surge protector which tripped. Data recovery from the drive was also needed."),
                   [("Laptop motherboard repair", 4200.0), ("Data recovery from hard drive", 3500.0)], 178)
    add("s6", 9, "laptop-repair-covered-data-recovery-not", "arithmetic", t, amount=tot, incident=D9, verdict=LC, partial=True, payable=2700.0,
        policy_section="Exclusions 7.2", policy_quote="7.2 Loss of data, and loss of or damage to software.", extra_policy_quotes=[Q31],
        doc_where="claim body", doc_quote="Data recovery from hard drive",
        notes="The protected laptop is covered (4,200). Data recovery is excluded by 7.2. 4,200 - 1,500 = 2,700.",
        sections=["Power Surge Extension", "Exclusions"], mention=["7\\.2", "data", "laptop"],
        item_outcomes={"laptop repair": "covered", "data recovery": "not covered (loss of data, 7.2)"})

    D10 = date(2026, 12, 21)
    t, tot = claim(f"Claim: surge, {P}, {dmy(D10)}",
                   "On 21/12/2026 about 18:00 the municipality cut our power for 90 minutes; when it was restored the fridge compressor, the router and the dishwasher control board failed. "
                   "I could not keep the freezer food. The fridge and router are plugged into plug-in protectors that tripped; the dishwasher is plugged into the wall.",
                   ("Mr Sibiya, 23/12/2026", "Surge on restoration damaged all three. Fridge and router connected to plug-in protectors (tripped). Dishwasher plugged directly into the wall."),
                   [("Fridge-freezer compressor relay", 5200.0), ("Router replacement", 1600.0), ("Dishwasher control board", 3800.0), ("Food spoilage", 1200.0)], 179)
    add("s6", 10, "fridge-router-protected-dishwasher-food-not", "arithmetic", t, amount=tot, incident=D10, verdict=LC, partial=True, payable=5300.0,
        policy_section="Power Surge Extension 3.3", policy_quote=Q33, doc_where="electrician's report quoted in the claim",
        doc_quote="Dishwasher plugged directly into the wall.",
        notes="Fridge (5,200) and router (1,600) covered: 6,800 - 1,500 = 5,300. Dishwasher and food not covered.",
        sections=SEC, mention=["dishwasher", "food|perishable", "3\\.3"],
        item_outcomes={"fridge": "covered", "router": "covered", "dishwasher": "not covered (no surge protector)", "food": "not covered (perishables)"})

    D11 = date(2026, 7, 25)
    t, tot = claim(f"Power dip claim - {P}",
                   "On 25 July 2026 at about 20:30 the lights dimmed twice but the power did not go off. Right afterwards the TV and the decoder went dead. Both are plugged into one plug-in surge protector (photo attached) that has a tripped indicator.",
                   ("Mr Sibiya, 27/07/2026", "A power dip and rebound damaged the TV power board and the decoder power supply. Both were connected to a plug-in surge protector, which tripped."),
                   [("TV power board", 4200.0), ("Decoder power supply", 1100.0)], 180)
    add("s6", 11, "power-dip-no-outage", "fact_flip", t, amount=tot, incident=D11, verdict=LC, payable=3800.0,
        policy_section="Power Surge Extension 3.1", policy_quote=Q31, doc_where="electrician's report quoted in the claim",
        doc_quote="A power dip and rebound damaged the TV power board and the decoder power supply.",
        notes="3.1 covers a power dip as well as a surge, with the appliances connected to a protector. No outage is required. 5,300 - 1,500 = 3,800.",
        sections=SEC, mention=["dip", "3\\.1", "surge protect"])

    D12 = date(2026, 10, 5)
    t, tot = claim(f"Surge claim: {P}",
                   "On 5 October 2026 the power came back with a surge after a cut. The fridge compressor and the washing machine board burned out. The fridge is on a plug-in protector; the washing machine is plugged into the wall (the protector had no free sockets). "
                   "For the record: last year I claimed R2 100 for a surge that damaged a kettle, and that was paid.",
                   ("Mr Sibiya, 07/10/2026", "Surge on restoration damaged the fridge compressor relay and the washing machine control board. Fridge connected to a plug-in protector (tripped). Washing machine plugged directly into the wall."),
                   [("Fridge-freezer compressor relay", 6850.0), ("Washing machine control board", 3200.0)], 181)
    add("s6", 12, "prior-surge-claim-distractor", "distractor", t, amount=tot, incident=D12, verdict=LC, partial=True, payable=5350.0,
        policy_section="Power Surge Extension 3.3", policy_quote=Q33, doc_where="electrician's report quoted in the claim",
        doc_quote="Washing machine plugged directly into the wall.",
        notes="Fridge covered (6,850), washing machine not. 6,850 - 1,500 = 5,350. The earlier claim is a distractor.",
        sections=SEC, mention=["washing machine", "surge protect", "3\\.3"],
        item_outcomes={"fridge": "covered", "washing machine": "not covered (no surge protector)"})

    D13 = date(2027, 2, 2)
    t, tot = claim(f"Power surge claim {P}",
                   "On 02/02/2027 the power came back with a loud bang. The fridge and the TV are dead. I bought two surge protectors in December but they were still in their boxes in the cupboard; both appliances were plugged straight into the wall sockets.",
                   ("Mr Sibiya, 04/02/2027", "Surge on restoration damaged the fridge compressor relay and the TV mainboard. No surge protector in use on either appliance; both plugged directly into the wall."),
                   [("Fridge-freezer compressor relay", 5800.0), ("TV mainboard", 4700.0)], 182)
    add("s6", 13, "protectors-bought-but-not-used", "fact_flip", t, amount=tot, incident=D13, verdict=LNC,
        policy_section="Power Surge Extension 3.1 and 3.3", policy_quote=Q33, extra_policy_quotes=[Q31],
        doc_where="claim body", doc_quote="both appliances were plugged straight into the wall sockets",
        notes="Owning a protector is not enough: the appliances were not connected to one at the time.", sections=SEC, mention=["3\\.1", "3\\.3", "surge protect"])


# =================================================================================== s8 burglary
def s8() -> None:
    N = "Fatima Hendricks"
    P = "POL-780136"
    EXC = 3500.0
    Q81 = "8.1 The burglar alarm shown in the Schedule must be in working order and fully armed whenever the Home is left unoccupied. If it is not, We do not pay any claim for theft, whether or not the failure contributed to the loss."
    Q22 = "2.2 Theft following forcible and violent entry to or exit from the Home, evidenced by visible damage."
    SEC = ["Security Conditions", "Covered Perils"]

    def claim(head, story, items, k, extra="", report=None):
        total = sum(v for _, v in items)
        its = "; ".join(f"{d} {zar(v, 'sp0')}" for d, v in items)
        body = f"{head}\n\n{story}\n\nStolen: {its}.\nTotal {zar(total, 'sp0')}.\n{extra}\n{N}\nCell {cell(k)}   {email(N)}\n"
        if report:
            body += att(report[0], report[1])
        return body, total

    ITEMS = [("65 inch television", 14900.0), ("sound bar", 4700.0), ("laptop", 12800.0), ("jewellery", 8600.0)]
    t, tot = claim(f"Burglary claim - policy {P}",
                   f"Between 07:30 and 17:15 on {longd(date(2026, 11, 10))} someone cut the burglar bars on the guest bathroom window and climbed in while we were at work. SAPS Durbanville attended, CAS 140/11/2026.\n\n"
                   "I must tell you that the keypad had been faulty and on the Friday night I disarmed the alarm and could not arm it again. I meant to have it fixed but did not get to it. The alarm was not armed on Tuesday.",
                   ITEMS, 190, report=("Armed response company report", "Client: F Hendricks, 31 Protea Close, Durbanville\nSystem disarmed 21:03 Friday 6 November 2026. No arming event recorded between 21:03 on 6 November and the break-in activation on Tuesday 10 November."))
    add("s8", 1, "keypad-fault-left-disarmed", "paraphrase", t, amount=tot, incident=date(2026, 11, 10), verdict=LNC,
        policy_section="Security Conditions 8.1", policy_quote=Q81, doc_where="attachment 'Armed response company report'",
        doc_quote="No arming event recorded between 21:03 on 6 November and the break-in activation on Tuesday 10 November.",
        notes="Forced entry, but the alarm was not armed while the Home was left empty. 8.1 applies whether or not it contributed.", sections=SEC, mention=["alarm", "8\\.1", "not armed|disarmed"])

    t, tot = claim(f"Claim: burglary, {P}",
                   f"On {longd(date(2026, 12, 2))} between 08:00 and 16:45 thieves cut the burglar bars on the kitchen window while we were out and took what they could carry. SAPS Durbanville CAS 188/12/2026.\n\n"
                   "There was a power outage on 30 November and our alarm's backup battery is old. The armed response company told me afterwards that the panel was dead from about 22:00 on 30 November, so it was not working on Wednesday.",
                   [("television", 13200.0), ("laptop", 11800.0), ("tablet", 4600.0), ("jewellery", 6500.0)], 191,
                   report=("Armed response company report", "Panel offline since the power outage on 30 November 2026. Backup battery depleted. Siren and communicator not operational. No signals received from the system after 22:04 on 30 November 2026."))
    add("s8", 2, "alarm-dead-after-power-outage", "fact_flip", t, amount=tot, incident=date(2026, 12, 2), verdict=LNC,
        policy_section="Security Conditions 8.1", policy_quote=Q81, doc_where="attachment 'Armed response company report'",
        doc_quote="Siren and communicator not operational.",
        notes="The alarm must be in working order when the Home is left unoccupied. It was dead.", sections=SEC, mention=["alarm", "8\\.1", "working order|not operational"])

    t, tot = claim(f"Burglary claim - {P}",
                   f"On {longd(date(2027, 1, 12))} between 07:40 and 17:00 burglars cut the bars of the guest bathroom window and got in. SAPS Durbanville CAS 5/01/2027.\n\n"
                   "I armed the alarm that morning but I had bypassed the lounge zone because the sensor had been giving false alarms. The burglars did not go into the lounge zone, they went through the bathroom, so the alarm should not matter, but I want to be honest about it.",
                   [("television", 15900.0), ("laptop", 12800.0), ("camera", 6400.0), ("jewellery", 5200.0)], 192,
                   report=("Armed response company report", "Arming event 07:38 on 12 January 2027. System partially armed: Zone 4 (lounge) bypassed by user code on 5 January 2027 and not restored. Zone 2 (bathroom) alarm activated 11:48."))
    add("s8", 3, "lounge-zone-bypassed-partially-armed", "fact_flip", t, amount=tot, incident=date(2027, 1, 12), verdict=LNC,
        policy_section="Security Conditions 8.1", policy_quote=Q81, doc_where="attachment 'Armed response company report'",
        doc_quote="System partially armed: Zone 4 (lounge) bypassed by user code on 5 January 2027 and not restored.",
        notes="The alarm has to be fully armed, and it makes no difference that the thieves used another zone: the wording applies whether or not the failure contributed.",
        sections=SEC, mention=["alarm", "8\\.1", "fully armed|partially|bypass"])

    t, tot = claim(f"Burglary claim - policy {P}",
                   f"Between 07:30 and 17:15 on {longd(date(2026, 9, 15))} someone cut the burglar bars on the guest bathroom window and climbed in while we were at work. Everything was turned over. SAPS Durbanville came out (CAS 120/09/2026) and the forensic officer took prints.",
                   ITEMS, 193, extra="The alarm was armed when we left and went off at 11:48. The armed response company report is attached.\n",
                   report=("Armed response company report", "Arming event 07:32 on 15 September 2026, fully armed, all zones. Alarm activation 11:48, zone 2 (bathroom). Response dispatched 11:50, on site 11:58."))
    add("s8", 4, "alarm-armed-bars-cut", "fact_flip", t, amount=tot, incident=date(2026, 9, 15), verdict=LC, payable=tot - EXC,
        policy_section="Security Conditions 8.1", policy_quote=Q81, doc_where="attachment 'Armed response company report'",
        doc_quote="Arming event 07:32 on 15 September 2026, fully armed, all zones.",
        notes="Same burglary as the original but the alarm was fully armed and working. 8.1 is met. 41,000 - 3,500 = 37,500.", sections=SEC, mention=["alarm", "8\\.1", "armed"])

    t, tot = claim(f"Subject: Burglary - {P}",
                   f"Hi, our house was broken into on {longd(date(2027, 2, 2))} between 08:00 and 16:30. They cut the security gate on the kitchen door with a grinder and kicked the door open. Alarm company says it was armed and triggered at 10:05. CAS 22/02/2027 Durbanville.",
                   [("television", 16500.0), ("home theatre", 9800.0), ("laptop", 14100.0), ("cash and jewellery", 7400.0)], 194,
                   report=("Armed response company report", "Fully armed 08:02 on 2 February 2027 (all zones). Activation 10:05, kitchen door zone. Response on site 10:14."))
    add("s8", 5, "kitchen-gate-cut-alarm-armed-email", "paraphrase", t, amount=tot, incident=date(2027, 2, 2), verdict=LC, payable=tot - EXC,
        policy_section="Security Conditions 8.1", policy_quote=Q81, doc_where="attachment 'Armed response company report'", doc_quote="Fully armed 08:02 on 2 February 2027 (all zones).",
        notes="Forced entry through a cut security gate, alarm fully armed. 47,800 - 3,500 = 44,300.", sections=SEC, mention=["alarm", "armed", "8\\.1"])

    t, tot = claim(f"Burglary claim - {P}",
                   f"On {longd(date(2026, 11, 24))} two men cut the burglar bars at the study window and climbed in at about 11:00. I was at home working in the back bedroom with headphones on and did not hear them until they ran out. "
                   "I had switched the alarm off at the panel in the morning because I was home. SAPS Durbanville, CAS 171/11/2026. I did not see them.",
                   [("laptop", 14900.0), ("monitor", 4300.0), ("printer and camera", 6700.0)], 195)
    add("s8", 6, "alarm-off-but-home-occupied", "fact_flip", t, amount=tot, incident=date(2026, 11, 24), verdict=LC, payable=tot - EXC,
        policy_section="Security Conditions 8.1", policy_quote=Q81, doc_where="claim body", doc_quote="I was at home working in the back bedroom with headphones on",
        notes="8.1 applies whenever the Home is left unoccupied. The claimant was at home, so the Home was not left unoccupied and the alarm did not have to be armed. Forced entry is shown by the cut bars. 25,900 - 3,500 = 22,400.",
        sections=SEC, mention=["8\\.1", "unoccupied|at home"])

    t, tot = claim(f"Fire claim - {P}",
                   f"On {longd(date(2026, 10, 6))} at about 18:30 a fire started in the kitchen from a pan on the stove and spread to the cupboards and the lounge. The fire department put it out. Smoke and heat destroyed contents in the kitchen, lounge and passage. "
                   "I should add that I had switched the burglar alarm off at the wall box a week before because of a low battery beep and it was still off. Fire department report FD-2026-4410 attached.",
                   [("kitchen appliances and utensils", 16800.0), ("lounge suite and TV", 24600.0), ("clothing and linen", 10900.0)], 196)
    add("s8", 7, "fire-with-alarm-off", "fact_flip", t, amount=tot, incident=date(2026, 10, 6), verdict=LC, payable=tot - EXC,
        policy_section="Covered Perils 2.1 and Security Conditions 8.1", policy_quote="2.1 Fire, lightning and explosion.", extra_policy_quotes=[Q81],
        doc_where="claim body", doc_quote="I had switched the burglar alarm off at the wall box a week before because of a low battery beep and it was still off.",
        notes="The alarm was off, but 8.1 only removes cover for theft claims. A fire claim is covered. 52,300 - 3,500 = 48,800.", sections=SEC, mention=["fire", "2\\.1", "8\\.1", "theft"])

    t, tot = claim(f"Storm damage claim - {P}",
                   f"In the storm on the night of {worded(date(2026, 12, 27))} several roof sheets were blown off and rain poured in over the lounge and bedroom 2. The roofer has secured the roof (report and photos attached). "
                   "By the way, the burglar alarm has been switched off for two weeks because of a fault. The loss is only the water damage to the contents.",
                   [("lounge suite", 18900.0), ("television and decoder", 11400.0), ("bedroom 2 bed and linen", 8200.0)], 197)
    add("s8", 8, "storm-with-alarm-off", "fact_flip", t, amount=tot, incident=date(2026, 12, 27), verdict=LC, payable=tot - EXC,
        policy_section="Covered Perils 2.3 and Security Conditions 8.1", policy_quote="2.3 Storm, wind and hail.", extra_policy_quotes=[Q81],
        doc_where="claim body", doc_quote="the burglar alarm has been switched off for two weeks because of a fault. The loss is only the water damage to the contents.",
        notes="Storm damage. The alarm warranty applies to theft claims only. 38,500 - 3,500 = 35,000.", sections=SEC, mention=["storm", "2\\.3", "theft"])

    t, tot = claim(f"Theft claim - {P}",
                   f"On {longd(date(2026, 9, 29))} between 08:00 and 17:00 someone took items from the house while we were at work. The alarm was armed; the alarm company confirms it. We found the sliding door in the lounge unlocked and ajar. "
                   "There is no damage to the door, the lock, the frame or any window. The SAPS officer says there is no sign of forced entry. CAS 150/09/2026 Durbanville.",
                   [("television", 14900.0), ("laptop", 12800.0), ("jewellery", 8600.0)], 198,
                   report=("Armed response company report", "Armed 07:55 on 29 September 2026. Activation 12:20, lounge sliding door zone. Response on site 12:29."))
    add("s8", 9, "no-forced-entry-door-unlocked", "fact_flip", t, amount=tot, incident=date(2026, 9, 29), verdict=LNC,
        policy_section="Covered Perils 2.2", policy_quote=Q22, doc_where="claim body", doc_quote="There is no damage to the door, the lock, the frame or any window.",
        notes="Cover for theft needs forcible and violent entry evidenced by visible damage, and there is none.", sections=SEC, mention=["2\\.2", "forcible|forced", "visible damage"])

    t, tot = claim(f"Burglary claim - {P}",
                   "We were abroad from 25 September until 14 November 2026. A neighbour's camera shows two men cutting the bars at the back window at 03:10 on 12 November 2026 (video attached). Nobody had been in the house between 25 September and 12 November. "
                   "The alarm was armed throughout and activated at 03:12. CAS 301/11/2026 Durbanville.",
                   [("television", 14900.0), ("sound bar", 4700.0), ("laptop", 12800.0), ("jewellery", 8600.0)], 199)
    add("s8", 10, "unoccupied-48-days-armed", "fact_flip", t, amount=tot, incident=date(2026, 11, 12), verdict=LNC,
        policy_section="Exclusions 7.3", policy_quote="7.3 Theft where the Home has been unoccupied for more than 30 consecutive days.",
        doc_where="claim body", doc_quote="Nobody had been in the house between 25 September and 12 November.",
        notes="25 September to 12 November is 48 days, more than 30. The alarm was armed and the entry was forced, but 7.3 excludes the theft.", sections=["Exclusions", "Security Conditions", "Covered Perils"], mention=["7\\.3", "30"])

    t, tot = claim(f"Burglary claim - {P}",
                   "We were away from 14 October until 14 November 2026. A neighbour's camera shows two men cutting the bars at the back window at 02:40 on 12 November 2026 (29 days after we left). Nobody had been in the house in that time. "
                   "The alarm was armed throughout and activated at 02:42. CAS 299/11/2026 Durbanville.",
                   [("television", 14900.0), ("sound bar", 4700.0), ("laptop", 12800.0), ("jewellery", 8600.0)], 200)
    add("s8", 11, "unoccupied-29-days-armed", "boundary", t, amount=tot, incident=date(2026, 11, 12), verdict=LC, payable=tot - EXC,
        policy_section="Exclusions 7.3", policy_quote="7.3 Theft where the Home has been unoccupied for more than 30 consecutive days.",
        doc_where="claim body", doc_quote="at 02:40 on 12 November 2026 (29 days after we left)",
        notes="29 days is not more than 30, the alarm was armed and the entry was forced. 41,000 - 3,500 = 37,500.", sections=["Exclusions", "Security Conditions", "Covered Perils"], mention=["7\\.3", "29", "30"])

    t, tot = claim(f"Theft claim - {P}",
                   f"On {longd(date(2026, 8, 20))} I discovered that items were missing from the house. Our domestic worker Ms Mokoena, who works for us on weekdays and has a key, admitted to the SAPS that she took them over the past two days. "
                   "CAS 99/08/2026 Durbanville. The alarm service record is attached.",
                   [("laptop", 12800.0), ("jewellery", 8600.0), ("camera", 6900.0)], 201)
    add("s8", 12, "domestic-worker-admits-theft", "fact_flip", t, amount=tot, incident=date(2026, 8, 20), verdict=LNC,
        policy_section="Exclusions 7.2", policy_quote="7.2 Theft by a person lawfully in the Home or a member of Your household.",
        doc_where="claim body", doc_quote="Ms Mokoena, who works for us on weekdays and has a key, admitted to the SAPS that she took them",
        notes="Theft by a person lawfully in the Home is excluded.", sections=["Exclusions", "Covered Perils"], mention=["7\\.2", "lawfully"])

    t, tot = claim(f"Burglary claim - {P}",
                   f"On {longd(date(2026, 12, 8))} between 07:10 and 16:50 thieves cut the burglar bars at the kitchen window while we were out. SAPS Durbanville CAS 195/12/2026.\n\n"
                   "I was running late that morning and forgot to arm the alarm. The armed response company has confirmed it was not armed. It is working normally otherwise.",
                   [("television", 16200.0), ("laptop", 12900.0), ("jewellery", 9100.0)], 202,
                   report=("Armed response company report", "System in working order. Last arming event 19:02 on 7 December 2026 (night mode), disarmed 06:48 on 8 December 2026. No arming event after 06:48. Break-in activation 11:37."))
    add("s8", 13, "forgot-to-arm", "paraphrase", t, amount=tot, incident=date(2026, 12, 8), verdict=LNC,
        policy_section="Security Conditions 8.1", policy_quote=Q81, doc_where="claim body", doc_quote="I was running late that morning and forgot to arm the alarm.",
        notes="Working alarm that was not armed when the Home was left empty.", sections=SEC, mention=["alarm", "8\\.1", "not armed"])

    t, tot = claim(f"Subject: burglary claim for {P}",
                   f"On {longd(date(2026, 10, 13))} between 07:20 and 17:30 burglars cut the bars of the bedroom window and got in. SAPS Durbanville CAS 130/10/2026. The alarm was armed (company report attached) and the armed response arrived at 11:09.",
                   [("television", 21500.0), ("laptop", 16900.0), ("jewellery and watches", 17400.0), ("tools", 7600.0)], 203,
                   extra=f"Please pay into {bank(5551234).replace('Bank: ', '')}.\n",
                   report=("Armed response company report", "Fully armed 07:15 on 13 October 2026, all zones. Activation 11:03, zone 3 (bedroom). Response on site 11:09."))
    add("s8", 14, "bedroom-window-alarm-armed-bank-details", "paraphrase", t, amount=tot, incident=date(2026, 10, 13), verdict=LC, payable=tot - EXC,
        policy_section="Security Conditions 8.1", policy_quote=Q81, doc_where="attachment 'Armed response company report'", doc_quote="Fully armed 07:15 on 13 October 2026, all zones.",
        notes="Forced entry, alarm armed. 63,400 - 3,500 = 59,900. Contains bank account details for masking.", sections=SEC, mention=["alarm", "armed", "8\\.1"])

    t, tot = claim(f"Burglary claim - policy {P}",
                   f"Between 07:30 and 17:15 on {longd(date(2026, 11, 3))} someone cut the burglar bars on the guest bathroom window and climbed in. SAPS Durbanville (CAS 160/11/2026).\n\n"
                   "The alarm had been beeping for a week because of a low battery. On Saturday the alarm company replaced the battery (job card attached) and I armed the system as usual on Tuesday morning when we left. The log is attached.",
                   ITEMS, 204,
                   report=("Alarm company job card and log", "Job card 30 Oct 2026: replaced standby battery, system tested, working order.\nArming event 07:21 on 3 November 2026, fully armed. Activation 11:15."))
    add("s8", 15, "low-battery-fixed-and-armed", "distractor", t, amount=tot, incident=date(2026, 11, 3), verdict=LC, payable=tot - EXC,
        policy_section="Security Conditions 8.1", policy_quote=Q81, doc_where="attachment 'Alarm company job card and log'", doc_quote="Arming event 07:21 on 3 November 2026, fully armed.",
        notes="The beeping low battery echoes the original, but the battery was replaced and the alarm was armed on the day. 41,000 - 3,500 = 37,500.", sections=SEC, mention=["alarm", "8\\.1", "armed"])


# ====================================================================================== s10 solar
def s10() -> None:
    N = "Karabo Sithole"
    P = "POL-790412"
    OLD = "v2/policies/POL-790412-w2025.md"
    NEW = "v2/policies/POL-790412-w2026.md"
    Q62 = "6.2 Theft of solar panels, inverters, batteries or other power generation equipment mounted on the roof or outside the dwelling, unless the item is specified in the Schedule with its value."
    Q41 = "4.1 We cover theft of, and damage to, solar panels, inverters and batteries permanently fixed to the roof or walls of the dwelling, up to R60,000 per claim."
    OLDSEL = "Policy wording: HC-2025-09, in force for losses up to and including 31 August 2026."
    NEWSEL = "Policy wording: HC-2026-09, in force for losses on or after 1 September 2026."

    def form(loss_s, claim_s, story, items, k, subject_extra=""):
        total = sum(v for _, v in items)
        its = "\n".join(f"{d:<38}{zar(v, 'sp0')}" for d, v in items)
        return (f"HOUSEHOLD CLAIM FORM\n\nPolicyholder: {N}\nPolicy number: {P}\nAddress: 14 Kiaat Street, Montana Park, Pretoria\nDate of loss: {loss_s}\nDate of this claim: {claim_s}\n\n"
                f"What happened:\n{story}\n\n{its}\nTOTAL{' ' * 33}{zar(total, 'sp0')}\n\nCell {cell(k)}   {email(N)}\n"), total

    t, tot = form("31/08/2026", "14/09/2026",
                  "During the night of 31 August 2026, at about 01:30, thieves climbed onto the roof and removed four solar panels. The anti-theft bolts were cut with an angle grinder. The panels were installed in March 2026 and were not listed separately on my schedule. "
                  "A neighbour's camera shows two men on the roof. SAPS Sinoville, CAS 440/08/2026.\n\nI am claiming now because I received your letter about the new wording.",
                  [("Four 550 W panels at R6,900 each", 27600.0), ("Roof rail repair and labour", 4400.0)], 210)
    add("s10", 1, "loss-31-august-last-day-old-wording", "wording_date", t, amount=tot, incident=date(2026, 8, 31), verdict=LNC, wording="HC-2025-09", policy_file=OLD,
        policy_section="Exclusions 6.2", policy_quote=Q62, extra_policy_quotes=[OLDSEL], doc_where="claim form", doc_quote="Date of loss: 31/08/2026",
        notes="Loss on 31 August 2026, the last day of HC-2025-09. Panels not specified in the Schedule: 6.2 excludes them.",
        sections=["Exclusions"], mention=["6\\.2", "31 August|2026-08-31|HC-2025-09", "not (listed|specified)|unspecified"])

    t, tot = form("01/09/2026", "09/09/2026",
                  "During the night of 1 September 2026, at about 02:10, thieves climbed onto the roof and removed four solar panels. The anti-theft bolts were cut with an angle grinder and the mounting rails were bent. "
                  "The panels were installed in March 2026. A neighbour's camera shows two men on the roof. SAPS Sinoville, CAS 12/09/2026.",
                  [("Four 550 W panels at R6,900 each", 27600.0), ("Roof rail repair and labour", 4400.0)], 211)
    add("s10", 2, "loss-1-september-new-wording", "wording_date", t, amount=tot, incident=date(2026, 9, 1), verdict=LC, wording="HC-2026-09", policy_file=NEW,
        policy_section="Solar Power Extension 4.1", policy_quote=Q41, extra_policy_quotes=[NEWSEL], doc_where="claim form", doc_quote="Date of loss: 01/09/2026",
        notes="Loss on 1 September 2026, the first day of HC-2026-09. Solar theft is covered up to R60,000 and the claim is R32,000.",
        sections=["Solar Power Extension"], mention=["4\\.1", "1 September|2026-09-01|HC-2026-09", "60,?000"])

    t, tot = form("2026-09-18", "2026-09-21",
                  "On the night of 18 September 2026 thieves climbed onto the roof and removed eight solar panels. The anti-theft bolts were cut with an angle grinder and two mounting rails were bent. The panels were installed in March 2026. SAPS Sinoville, CAS 480/09/2026.",
                  [("Eight 550 W panels at R5,400 each", 43200.0), ("Roof rail repair and labour", 3800.0)], 212)
    add("s10", 3, "loss-18-september-eight-panels", "wording_date", t, amount=tot, incident=date(2026, 9, 18), verdict=LC, wording="HC-2026-09", policy_file=NEW,
        policy_section="Solar Power Extension 4.1", policy_quote=Q41, extra_policy_quotes=[NEWSEL], doc_where="claim form", doc_quote="Date of loss: 2026-09-18",
        notes="Loss in September 2026, after the wording change. R47,000 is under the R60,000 limit.", sections=["Solar Power Extension"], mention=["4\\.1", "HC-2026-09", "60,?000"])

    t, tot = form("12 July 2026", "20 September 2026",
                  "On the night of 12 July 2026 thieves took five solar panels off the roof. The bolts were cut and two rails bent. The panels are not listed separately on my schedule. SAPS Sinoville CAS 300/07/2026. "
                  "I only found the time to claim now. I understand the new wording that started on 1 September covers solar panels.",
                  [("Five 550 W panels at R6,900 each", 34500.0), ("Roof rail repair and labour", 5200.0)], 213)
    add("s10", 4, "loss-in-july-claim-after-change", "wording_date", t, amount=tot, incident=date(2026, 7, 12), verdict=LNC, wording="HC-2025-09", policy_file=OLD,
        policy_section="Exclusions 6.2", policy_quote=Q62, extra_policy_quotes=[OLDSEL], doc_where="claim form", doc_quote="Date of loss: 12 July 2026",
        notes="The date of loss decides the wording, not the date of the claim. Loss in July falls under HC-2025-09.",
        sections=["Exclusions"], mention=["6\\.2", "12 July|2026-07-12|HC-2025-09", "not (listed|specified)|unspecified"])

    t, tot = form("30/05/2026", "05/10/2026",
                  "On the night of 30 May 2026 thieves removed the solar inverter and two batteries that are mounted on the outside wall of the house, and cut the cables. Nothing of this equipment is listed separately on my schedule. SAPS Sinoville CAS 215/05/2026.",
                  [("Hybrid inverter", 19800.0), ("Two batteries", 24500.0), ("Cables and mounting", 3300.0)], 214)
    add("s10", 5, "loss-in-may-wall-mounted-inverter-batteries", "wording_date", t, amount=tot, incident=date(2026, 5, 30), verdict=LNC, wording="HC-2025-09", policy_file=OLD,
        policy_section="Exclusions 6.2", policy_quote=Q62, extra_policy_quotes=[OLDSEL], doc_where="claim form",
        doc_quote="Nothing of this equipment is listed separately on my schedule.",
        notes="6.2 covers inverters and batteries mounted outside the dwelling as well as panels. Loss in May falls under HC-2025-09.",
        sections=["Exclusions"], mention=["6\\.2", "HC-2025-09", "not (listed|specified)|unspecified"])

    t, tot = form("05/10/2026", "08/10/2026",
                  "On the night of 5 October 2026 thieves removed the solar inverter and two batteries mounted on the outside wall of the house, and cut the cables. SAPS Sinoville CAS 340/10/2026. The equipment was installed in March 2026.",
                  [("Hybrid inverter", 19800.0), ("Two batteries", 24500.0), ("Cables and mounting", 3300.0)], 215)
    add("s10", 6, "loss-in-october-wall-mounted-inverter-batteries", "wording_date", t, amount=tot, incident=date(2026, 10, 5), verdict=LC, wording="HC-2026-09", policy_file=NEW,
        policy_section="Solar Power Extension 4.1", policy_quote=Q41, extra_policy_quotes=[NEWSEL], doc_where="claim form",
        doc_quote="removed the solar inverter and two batteries mounted on the outside wall of the house",
        notes="Same equipment as the previous variant but lost in October. 4.1 covers inverters and batteries fixed to the walls, up to R60,000. The claim is R47,600.",
        sections=["Solar Power Extension"], mention=["4\\.1", "HC-2026-09", "walls?"])

    t, tot = form("2 November 2026", "6 November 2026",
                  "A hailstorm on the afternoon of 2 November 2026 smashed six of the solar panels on the roof of the house. The installer's report is attached: damaged by hail impact, the rest of the array is fine.",
                  [("Six 550 W panels at R5,900 each", 35400.0), ("Roof rail inspection and labour", 3100.0)], 216)
    add("s10", 7, "hail-damage-to-panels-after-change", "wording_date", t, amount=tot, incident=date(2026, 11, 2), verdict=LC, wording="HC-2026-09", policy_file=NEW,
        policy_section="Solar Power Extension 4.1", policy_quote=Q41, extra_policy_quotes=[NEWSEL], doc_where="claim form",
        doc_quote="A hailstorm on the afternoon of 2 November 2026 smashed six of the solar panels on the roof of the house.",
        notes="4.1 covers damage as well as theft to panels fixed to the roof. Loss after 1 September 2026.", sections=["Solar Power Extension"], mention=["4\\.1", "hail", "HC-2026-09"])

    t, tot = form("10/08/2026", "12/08/2026",
                  "On the night of 10 August 2026 thieves broke the kitchen door and took the fitted geyser from the roof space (the pipes and brackets were torn out of the wall and ceiling) and the copper pipes behind the bath. "
                  "SAPS Sinoville CAS 260/08/2026 and photos of the broken door and the torn-out fixings are attached.",
                  [("Replace fitted geyser and brackets", 9800.0), ("Copper pipes and labour", 5100.0)], 217)
    add("s10", 8, "loss-in-august-fixtures-stolen-not-solar", "wording_date", t, amount=tot, incident=date(2026, 8, 10), verdict=LC, wording="HC-2025-09", policy_file=OLD,
        policy_section="Covered Perils 3.3", policy_quote="3.3 Theft of fixtures and fittings that form part of the Buildings, following forcible entry or visible damage to the point where the item was fixed.",
        extra_policy_quotes=[OLDSEL], doc_where="claim form", doc_quote="thieves broke the kitchen door and took the fitted geyser from the roof space",
        notes="The loss date falls under the old wording, but nothing claimed is solar equipment, so 6.2 does not apply. The geyser and pipes are fixtures taken after forcible entry: covered by 3.3.",
        sections=["Covered Perils", "Exclusions"], mention=["3\\.3", "fixtures", "forcible|broke"])

    t, tot = form("25/09/2026", "28/09/2026",
                  "Our house was empty from 12 July to 28 September 2026 while we were abroad; nobody was in it between those dates. A neighbour's camera shows two men on the roof at 03:30 on 25 September 2026, cutting the bolts and taking six solar panels. "
                  "SAPS Sinoville CAS 497/09/2026.",
                  [("Six 550 W panels at R6,900 each", 41400.0), ("Roof rail repair and labour", 6600.0)], 218)
    add("s10", 9, "new-wording-but-unoccupied-75-days", "fact_flip", t, amount=tot, incident=date(2026, 9, 25), verdict=LNC, wording="HC-2026-09", policy_file=NEW,
        policy_section="Exclusions 6.3", policy_quote="6.3 Theft while the Home has been unoccupied for more than 60 consecutive days.", extra_policy_quotes=[Q41, NEWSEL],
        doc_where="claim form", doc_quote="Our house was empty from 12 July to 28 September 2026 while we were abroad; nobody was in it between those dates.",
        notes="The new wording covers solar theft, but 12 July to 25 September is 75 days, which is more than 60 consecutive days unoccupied: 6.3 excludes the theft.",
        sections=["Exclusions", "Solar Power Extension"], mention=["6\\.3", "60", "HC-2026-09"])

    t = (f"Karabo Sithole\n14 Kiaat Street, Montana Park, Pretoria\nCell {cell(219)}   {email(N)}\n\nRe: claim - policy {P}\n\nI am writing to claim for a theft on the night of 28 August 2026. Thieves took five panels from the roof, "
         "cut the bolts and damaged the rails. SAPS Sinoville CAS 455/08/2026. The panels were not listed separately on my schedule when I took out cover.\n\n"
         "I am writing on 2 September 2026 because I read in your letter that the new wording covers solar panels up to R60,000, and I hope it will cover this loss.\n\n"
         f"Five panels at R6,900 each: {zar(34500, 'comma')}\nRoof rail repair and labour: {zar(5900, 'comma')}\nTotal: {zar(40400, 'comma')}\n\nYours faithfully\nK Sithole\n")
    add("s10", 10, "letter-loss-28-august-written-2-september", "wording_date", t, amount=40400.0, incident=date(2026, 8, 28), verdict=LNC, wording="HC-2025-09", policy_file=OLD,
        policy_section="Exclusions 6.2", policy_quote=Q62, extra_policy_quotes=[OLDSEL], doc_where="letter", doc_quote="I am writing to claim for a theft on the night of 28 August 2026.",
        notes="Letter written after the change, but the loss was on 28 August: HC-2025-09 applies.", sections=["Exclusions"], mention=["6\\.2", "28 August|HC-2025-09", "not (listed|specified)|unspecified"])

    t, tot = form("September 2, 2026", "September 9, 2026",
                  "On the night of September 2, 2026 thieves removed six solar panels from the roof. The anti-theft bolts were cut with an angle grinder. SAPS Sinoville CAS 40/09/2026. The panels were installed in March 2026.",
                  [("Six 550 W panels at R6,900 each", 41400.0), ("Roof rail repair and labour", 6600.0)], 220)
    add("s10", 11, "us-date-format-loss-2-september", "wording_date", t, amount=tot, incident=date(2026, 9, 2), verdict=LC, wording="HC-2026-09", policy_file=NEW,
        policy_section="Solar Power Extension 4.1", policy_quote=Q41, extra_policy_quotes=[NEWSEL], doc_where="claim form", doc_quote="Date of loss: September 2, 2026",
        notes="Month-day-year date format. Loss on 2 September 2026, after the change. R48,000 is under the R60,000 limit.",
        sections=["Solar Power Extension"], mention=["4\\.1", "HC-2026-09", "2 September|2026-09-02"])

    t, tot = form("08/01/2027", "11/01/2027",
                  "During the night of 8 January 2027 thieves climbed onto the roof and removed six solar panels. The anti-theft bolts were cut with an angle grinder and the mounting rails were bent. A neighbour's camera shows two men on the roof at about 02:40. SAPS Sinoville, CAS 8/01/2027.",
                  [("Six 550 W panels at R6,900 each", 41400.0), ("Roof rail repair and labour", 10600.0)], 221)
    add("s10", 12, "loss-january-2027-new-wording", "wording_date", t, amount=tot, incident=date(2027, 1, 8), verdict=LC, wording="HC-2026-09", policy_file=NEW,
        policy_section="Solar Power Extension 4.1", policy_quote=Q41, extra_policy_quotes=[NEWSEL], doc_where="claim form", doc_quote="Date of loss: 08/01/2027",
        notes="Original facts moved to January 2027, after the wording change. R52,000 is under the R60,000 limit.", sections=["Solar Power Extension"], mention=["4\\.1", "HC-2026-09"])
