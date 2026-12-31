"""Claim documents and their attachments.

A v2 claim is a folder: the claim form plus zero or more attachments.

    raw/<claim_id>/claim.txt
    raw/<claim_id>/attachments/<name>.txt

The sample claims keep attachments inline after a "--- Title ---" line. split_attachments turns
those into separate files at upload time, so the extraction agent has to open them with a tool.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

_MARKER = re.compile(r"^-{3}\s*(?P<title>[^-\n].*?)\s*-{3}\s*$", re.MULTILINE)


@dataclass(frozen=True)
class Attachment:
    name: str   # file name, e.g. tracker-incident-report.txt
    title: str  # the title line as written
    text: str


def slug(text: str) -> str:
    text = re.sub(r"\(.*?\)", "", text).casefold()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-") or "attachment"


def claim_id_for(key: str) -> str:
    """claims/claim-s3-motor-speed.txt -> claim-s3-motor-speed."""
    name = key.rsplit("/", 1)[-1]
    return name[:-4] if name.endswith(".txt") else name


def split_attachments(text: str) -> tuple[str, list[Attachment]]:
    """Return the claim form and the attachments that follow "--- Title ---" lines."""
    matches = list(_MARKER.finditer(text))
    if not matches:
        return text.strip() + "\n", []
    form = text[: matches[0].start()].rstrip() + "\n"
    attachments, seen = [], set()
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[m.end():end].strip()
        name = slug(m.group("title"))
        while name in seen:
            name += "-2"
        seen.add(name)
        attachments.append(Attachment(f"{name}.txt", m.group("title"), body + "\n"))
    return form, attachments


def sha256(data: str | bytes) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()
