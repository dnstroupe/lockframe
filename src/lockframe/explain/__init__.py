"""Optional plain-English notes for flagged shots (Gemini free tier). Off by default.

Only the reference image, the flagged crop and the flag type are ever sent. The output must
match ``Note`` exactly or it is dropped, and a note never changes the verdict.
"""

from __future__ import annotations

import hashlib
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

NoteCategory = Literal["face", "hair", "outfit", "prop", "color", "body", "other"]


class Note(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    category: NoteCategory
    summary: str = Field(min_length=3, max_length=160)
    confidence: Literal["low", "medium", "high"]


def note_input_hash(model: str, reference: bytes, crop: bytes, flag_type: str) -> str:
    """Cache key for a note: the same inputs never cost a second request."""
    digest = hashlib.sha256()
    for part in (model.encode(), reference, crop, flag_type.encode()):
        digest.update(len(part).to_bytes(8, "big"))
        digest.update(part)
    return digest.hexdigest()


def parse_note(raw: str) -> Note | None:
    """Validate the model's JSON. Anything that doesn't fit the schema is discarded."""
    try:
        return Note.model_validate_json(raw)
    except ValueError:
        return None
