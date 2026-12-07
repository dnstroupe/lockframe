"""The model registry: what each model is, where it comes from, its license, and its hash."""

from __future__ import annotations

import hashlib
import tomllib
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any

_HEX64 = frozenset("0123456789abcdef")


class UnpinnedModelError(RuntimeError):
    """The model has no recorded hash, so Lockframe refuses to load it."""


class HashMismatchError(RuntimeError):
    """The file on disk is not the file the registry describes."""


@dataclass(frozen=True)
class ModelSpec:
    id: str
    task: str
    version: str
    url: str
    sha256: str | None
    license: str
    commercial_use: bool
    notes: str = ""

    @property
    def pinned(self) -> bool:
        return self.sha256 is not None


def _parse(entry: dict[str, Any]) -> ModelSpec:
    digest = str(entry.get("sha256", "")).lower() or None
    if digest is not None and (len(digest) != 64 or not set(digest) <= _HEX64):
        raise ValueError(f"model {entry.get('id')!r}: sha256 must be 64 hex characters")
    return ModelSpec(
        id=str(entry["id"]),
        task=str(entry["task"]),
        version=str(entry["version"]),
        url=str(entry["url"]),
        sha256=digest,
        license=str(entry["license"]),
        commercial_use=bool(entry["commercial_use"]),
        notes=str(entry.get("notes", "")),
    )


def load_registry(path: Path | None = None) -> list[ModelSpec]:
    """Read models.toml. Defaults to the copy shipped inside the package."""
    if path is None:
        raw = resources.files("lockframe.models").joinpath("models.toml").read_text("utf-8")
    else:
        raw = path.read_text("utf-8")
    entries = tomllib.loads(raw).get("model", [])
    specs = [_parse(e) for e in entries]
    ids = [s.id for s in specs]
    if len(ids) != len(set(ids)):
        raise ValueError(f"duplicate model ids in registry: {ids}")
    return specs


def sha256_file(path: Path, chunk_size: int = 1 << 20) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify(spec: ModelSpec, path: Path) -> None:
    """Raise unless ``path`` is exactly the file the registry pinned."""
    if spec.sha256 is None:
        raise UnpinnedModelError(f"model {spec.id!r} has no pinned sha256 in models.toml")
    actual = sha256_file(path)
    if actual != spec.sha256:
        raise HashMismatchError(
            f"model {spec.id!r}: expected sha256 {spec.sha256}, got {actual} for {path}"
        )
