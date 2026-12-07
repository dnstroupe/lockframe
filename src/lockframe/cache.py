"""Content-addressed SQLite cache.

Embeddings are keyed by crop and by model id *and* version, so swapping a model can never
mix old vectors with new ones, and re-running after editing one clip only redoes that clip.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from types import TracebackType

import numpy as np
from numpy.typing import ArrayLike, NDArray

SCHEMA_VERSION = 1

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS runs (
  run_id TEXT PRIMARY KEY, config_hash TEXT NOT NULL, models TEXT NOT NULL,
  started_at TEXT NOT NULL, finished_at TEXT, verdict TEXT
);
CREATE TABLE IF NOT EXISTS clips (
  clip_hash TEXT PRIMARY KEY, path TEXT NOT NULL, duration_s REAL, fps REAL
);
CREATE TABLE IF NOT EXISTS shots (
  clip_hash TEXT NOT NULL REFERENCES clips(clip_hash), idx INTEGER NOT NULL,
  start_frame INTEGER NOT NULL, end_frame INTEGER NOT NULL,
  PRIMARY KEY (clip_hash, idx)
);
CREATE TABLE IF NOT EXISTS frames (
  frame_hash TEXT PRIMARY KEY, clip_hash TEXT NOT NULL, shot_idx INTEGER NOT NULL,
  frame_no INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS crops (
  crop_id TEXT PRIMARY KEY, frame_hash TEXT NOT NULL REFERENCES frames(frame_hash),
  x INTEGER NOT NULL, y INTEGER NOT NULL, w INTEGER NOT NULL, h INTEGER NOT NULL,
  detector TEXT NOT NULL, quality REAL NOT NULL, assigned_look TEXT
);
CREATE TABLE IF NOT EXISTS embeddings (
  crop_id TEXT NOT NULL, model_id TEXT NOT NULL, model_version TEXT NOT NULL,
  dim INTEGER NOT NULL, vector BLOB NOT NULL,
  PRIMARY KEY (crop_id, model_id, model_version)
);
CREATE TABLE IF NOT EXISTS scores (
  run_id TEXT NOT NULL, shot TEXT NOT NULL, look TEXT NOT NULL,
  measures TEXT NOT NULL, combined REAL NOT NULL,
  PRIMARY KEY (run_id, shot, look)
);
CREATE TABLE IF NOT EXISTS flags (
  run_id TEXT NOT NULL, shot TEXT NOT NULL, look TEXT NOT NULL, type TEXT NOT NULL,
  severity TEXT NOT NULL, score REAL NOT NULL, threshold REAL NOT NULL, margin REAL NOT NULL,
  waived INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (run_id, shot, look, type)
);
CREATE TABLE IF NOT EXISTS notes (input_hash TEXT PRIMARY KEY, body TEXT NOT NULL);
"""


class Cache:
    def __init__(self, path: Path | str) -> None:
        self._conn = sqlite3.connect(str(path))
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.executescript(SCHEMA)
        self._conn.execute(
            "INSERT OR IGNORE INTO meta (key, value) VALUES ('schema_version', ?)",
            (str(SCHEMA_VERSION),),
        )
        self._conn.commit()

    def __enter__(self) -> Cache:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        self._conn.close()

    @property
    def schema_version(self) -> int:
        row = self._conn.execute("SELECT value FROM meta WHERE key = 'schema_version'").fetchone()
        return int(row[0])

    def put_embedding(
        self, crop_id: str, model_id: str, model_version: str, vector: ArrayLike
    ) -> None:
        arr = np.ascontiguousarray(vector, dtype=np.float32)
        if arr.ndim != 1:
            raise ValueError("embeddings are stored as 1-D vectors")
        self._conn.execute(
            "INSERT OR REPLACE INTO embeddings VALUES (?, ?, ?, ?, ?)",
            (crop_id, model_id, model_version, int(arr.shape[0]), arr.tobytes()),
        )
        self._conn.commit()

    def get_embedding(
        self, crop_id: str, model_id: str, model_version: str
    ) -> NDArray[np.float32] | None:
        row = self._conn.execute(
            "SELECT dim, vector FROM embeddings"
            " WHERE crop_id = ? AND model_id = ? AND model_version = ?",
            (crop_id, model_id, model_version),
        ).fetchone()
        if row is None:
            return None
        dim, blob = int(row[0]), bytes(row[1])
        arr = np.frombuffer(blob, dtype=np.float32)
        if arr.shape[0] != dim:
            raise ValueError(f"corrupt embedding for crop {crop_id!r}")
        return arr.copy()

    def get_note(self, input_hash: str) -> str | None:
        row = self._conn.execute(
            "SELECT body FROM notes WHERE input_hash = ?", (input_hash,)
        ).fetchone()
        return None if row is None else str(row[0])

    def put_note(self, input_hash: str, body: str) -> None:
        self._conn.execute("INSERT OR REPLACE INTO notes VALUES (?, ?)", (input_hash, body))
        self._conn.commit()
