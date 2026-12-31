"""South African PII patterns, checked in code after the guardrail has masked the text.

The guardrail holds the same patterns as regex entities. A regex cannot run the Luhn check that
the last digit of an SA ID number carries, so this pass confirms 13-digit candidates with Luhn,
masks any that the guardrail missed, and reports what it found. It is a second layer, not the
main control.

SA ID layout: YYMMDD SSSS C A Z. C is citizenship (0 or 1), A is 8 or 9, Z is the Luhn digit.
"""

from __future__ import annotations

import re

SA_ID = re.compile(r"(?<!\d)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{4}[01][89]\d(?!\d)")
SA_CELL = re.compile(r"(?:\+27[ -]?|(?<!\d)0)[6-8]\d[ -]?\d{3}[ -]?\d{4}(?!\d)")
SA_BANK_ACCOUNT = re.compile(r"(?i)\b(?:acc(?:ount)?|a/c)\.?\s*(?:no\.?|number)?\s*:?\s*\d{9,11}(?!\d)")

# Regex entities for the guardrail. Guardrails rejects lookarounds and inline flags, so these use
# word boundaries and character classes; the code pass above keeps the strict forms and the Luhn step.
GUARDRAIL_REGEXES = {
    "SA_ID_NUMBER": r"\b\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{4}[01][89]\d\b",
    "SA_CELL_NUMBER": r"(\+27[ -]?|\b0)[6-8]\d[ -]?\d{3}[ -]?\d{4}\b",
    "SA_BANK_ACCOUNT": r"\b([Aa][Cc][Cc]([Oo][Uu][Nn][Tt])?|[Aa]/[Cc])\.?\s*([Nn][Oo]\.?|[Nn][Uu][Mm][Bb][Ee][Rr])?\s*:?\s*\d{9,11}\b",
}


def luhn_ok(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def scrub(text: str) -> tuple[str, list[str]]:
    """Mask SA ID numbers (Luhn-valid only), SA cell numbers and bank account numbers."""
    found: list[str] = []

    def mask_id(m: re.Match[str]) -> str:
        if luhn_ok(m.group(0)):
            found.append("SA_ID_NUMBER")
            return "{SA_ID_NUMBER}"
        return m.group(0)

    def tag(name: str):
        def repl(_: re.Match[str]) -> str:
            found.append(name)
            return "{" + name + "}"
        return repl

    text = SA_ID.sub(mask_id, text)
    text = SA_CELL.sub(tag("SA_CELL_NUMBER"), text)
    text = SA_BANK_ACCOUNT.sub(tag("SA_BANK_ACCOUNT"), text)
    return text, sorted(set(found))
