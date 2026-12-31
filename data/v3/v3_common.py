"""Helpers for the claim definitions in src_*.py."""

YEAR = ("2026-01-01", "2026-12-31")


def C(id, group, w, pol, who, date, amount, ctype, verdict, mode, text, wq, dq, sched, notes, src=None,
      variant_of=None, fact=None, payable=None, partial=False, must=(), period=YEAR, flags=()):
    """One claim. wq = [(wording quote, pdf page), ...] (first is the deciding one);
    dq = (quote that is in the claim text, where it is)."""
    return dict(id=id, group=group, wording=w, pol=pol, claimant=who, date=date, amount=amount, ctype=ctype,
                verdict=verdict, mode=mode, text=text, wq=wq, dq=dq, sched=sched, notes=notes, src=src,
                variant_of=variant_of, fact=fact, payable=payable, partial=partial, must=list(must),
                period=period, flags=list(flags))


COV, REV, NOT = "LIKELY COVERED", "NEEDS REVIEW", "LIKELY NOT COVERED"


def sig(name, phone):
    first, last = name.lower().split()[0], name.lower().split()[-1]
    return f"Regards\n{name}\nCell {phone}   {first}.{last}@example.com"
