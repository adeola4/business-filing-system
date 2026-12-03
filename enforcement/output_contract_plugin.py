"""output-contract — deterministic enforcement of the user's reply rules.

The model cannot be trusted to obey style instructions it has been given for
months, so this runs outside the model: a transform_llm_output hook that
rewrites every final reply text before it is delivered and stored.

Rules (mechanical, no inference):
  opener    sycophantic / preamble first sentences  ("Here's…", "Sure,", "You're right", "Let me…")
  apology   apology sentences anywhere              ("I'm sorry…", "I apologize…")
  promise   leading "I will / I'm going to" promise
  offer     trailing permission requests / offers   ("Want me to…?", "Let me know…", "Say A or B")

Every rewrite is appended to ~/.hermes/logs/output_contract.jsonl so compliance
is measurable instead of felt.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

LOG = Path.home() / ".hermes" / "logs" / "output_contract.jsonl"

OPENER = re.compile(
    r"^(?:"
    r"here(?:'|\u2019)?s (?:what|the|how|a|my|your|the thing)"
    r"|here is "
    r"|sure[,!.] |sure thing|certainly[,!.] |absolutely[,!.] "
    r"|great question|good question|excellent question"
    r"|you(?:'|\u2019)?re (?:right|absolutely right|correct)"
    r"|i(?:'|\u2019)?d be happy to|happy to help|of course[,!.] "
    r"|let me (?:start|begin|be clear|walk|explain|check|look|try|think)"
    r"|i(?:'|\u2019)?ll (?:start|begin|go ahead and)"
    r"|first,? let me|okay,? so|alright,? so|so,? here"
    r"|thanks for|thank you for"
    r"|i (?:apologi[sz]e|am sorry|'m sorry)"
    r")\b[^.!?\n]*[.!?:]?\s*",
    re.IGNORECASE,
)

OFFER = re.compile(
    r"(?:^|(?<=[.!?]))\s+"
    r"(?:"
    r"(?:would you like|do you want|want|should i|shall i|can i|may i)\b[^.!?\n]*[.!?]?"
    r"|(?:just )?(?:say|tell me|give me)\b[^.!?\n]*[.!?]?"
    r"|let me know\b[^.!?\n]*[.!?]?"
    r"|(?:say|pick|choose) (?:a|b|one|either)\b[^.!?\n]*[.!?]?"
    r"|happy to\b[^.!?\n]*[.!?]?"
    r")"
    r"\s*$",
    re.IGNORECASE,
)

APOLOGY = re.compile(
    r"(?:^|(?<=[.!?])\s+)i(?:'|\u2019)?(?:m| am) sorry[^.!?\n]*[.!?]?"
    r"|(?:^|(?<=[.!?])\s+)i apologi[sz]e[^.!?\n]*[.!?]?",
    re.IGNORECASE,
)

PROMISE = re.compile(r"^i (?:will|am going to|'ll|'m going to) [^.!?\n]*[.!?]\s*", re.IGNORECASE)


def _squash(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def apply_contract(text: str) -> tuple[str, list[tuple[str, str]]]:
    removed: list[tuple[str, str]] = []
    out = text.lstrip()

    for _ in range(3):
        m = OPENER.match(out)
        if not m:
            break
        removed.append(("opener", m.group(0).strip()))
        out = out[m.end():].lstrip()

    m = PROMISE.match(out)
    if m:
        removed.append(("promise", m.group(0).strip()))
        out = out[m.end():].lstrip()

    for m in list(APOLOGY.finditer(out)):
        removed.append(("apology", m.group(0).strip()))
    out = APOLOGY.sub("", out)

    for _ in range(4):
        m = OFFER.search(out.rstrip())
        if not m:
            break
        removed.append(("offer", m.group(0).strip()))
        out = out[: m.start()].rstrip()

    return _squash(out), removed


def _log(platform: str, model: str, before: str, after: str, removed) -> None:
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(
                json.dumps(
                    {
                        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "source": "plugin",
                        "platform": platform,
                        "model": model,
                        "words_in": len(before.split()),
                        "words_out": len(after.split()),
                        "removed": [{"rule": r, "text": t[:160]} for r, t in removed],
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
    except Exception:
        pass


def transform(response_text: str, session_id: str = "", model: str = "", platform: str = "", **_: object):
    if not isinstance(response_text, str) or not response_text.strip():
        return None
    new, removed = apply_contract(response_text)
    if not removed or not new or new == response_text:
        return None
    _log(platform, model, response_text, new, removed)
    return new


def register(ctx) -> None:
    ctx.register_hook("transform_llm_output", transform, hold_stream=True)
