"""Pydantic models describing the JSON the read endpoints return today.

These are descriptive only: they are not yet wired into the routes as
``response_model=`` and nothing in the app imports them. They exist so the
payload shapes are written down and checked by tests/test_api_schemas.py.
Models allow extra keys so adding a field to a response doesn't break them.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


class _Model(BaseModel):
    model_config = ConfigDict(extra="allow")


# --- GET /api/config ---------------------------------------------------------

class ConfigResponse(_Model):
    music_dir: str | None
    find_dir: str | None
    watch: bool
    spotify_configured: bool
    spotify_connected: bool
    spotify_user: str | None
    rubberband: bool
    ffmpeg: bool
    demucs_model: str
    lookup_configured: bool


# --- GET /api/library --------------------------------------------------------

class TrackRow(_Model):
    """A row of the tracks table. Analysis fields are null when `error` is set."""

    id: int
    path: str
    mtime: float
    size: int
    title: str | None
    artist: str | None
    duration: float | None
    bpm: float | None
    key_pc: int | None
    mode: str | None
    key_name: str | None
    camelot: str | None
    key_confidence: float | None
    error: str | None
    analyzed_at: float | None
    version: int


# --- ranking entities (playlist rows and /api/pairs) ---------------------------

class Entity(_Model):
    """A rankable track: your analysed file ("t<id>") or a looked-up one ("s<key>")."""

    id: str
    local_id: int | None
    source: str  # "analysis" or "getsongbpm"
    title: str | None
    artist: str | None
    bpm: float | None
    key_pc: int | None
    mode: str | None
    key_name: str | None
    camelot: str | None
    key_confidence: float | None = None  # absent for looked-up tracks


# --- GET /api/playlist -------------------------------------------------------

class LookupRow(_Model):
    """A row of the lookups table (only returned when status == "found")."""

    lookup_key: str
    status: str
    bpm: float | None
    key_pc: int | None
    mode: str | None
    key_name: str | None
    camelot: str | None
    source_id: str | None
    matched_title: str | None
    matched_artist: str | None
    match_score: float | None
    fetched_at: float


class PlaylistTrack(_Model):
    playlist_id: str
    position: int
    spotify_id: str | None
    title: str
    artists: list[str]
    duration_ms: int | None
    track_id: int | None
    match_score: float | None
    local: TrackRow | None
    lookup: LookupRow | None
    lookup_status: str | None
    entity: Entity | None


class PlaylistResponse(_Model):
    """GET /api/playlist returns this, or null when no playlist is loaded."""

    id: str
    name: str | None
    url: str | None
    fetched_at: float | None
    tracks: list[PlaylistTrack]
    lookup_configured: bool


# --- GET /api/pairs ----------------------------------------------------------

class Pair(_Model):
    a: str
    b: str
    score: float
    key_score: float
    tempo_score: float
    key_relation: str | None
    key_shift: int
    tempo_ratio: float
    stretch: float
    tempo_diff_pct: float
    reasons: list[str]


class PairsResponse(_Model):
    tracks: dict[str, Entity]
    pairs: list[Pair]
    total_tracks: int


# --- GET /api/jobs, /api/jobs/{id} -------------------------------------------

class JobRow(_Model):
    id: str
    kind: str  # scan, lookup, find, draft
    status: str  # queued, running, done, failed, cancelled
    progress: float
    message: str | None
    params: dict[str, Any]
    result: dict[str, Any] | None
    error: str | None
    cancel: int
    created_at: float
    updated_at: float


# --- GET /api/drafts ---------------------------------------------------------

class Draft(_Model):
    """The result of a finished draft job, as built by render.render_draft."""

    draft_id: str
    a: int
    b: int
    title: str
    duration: float
    stretch: float
    tempo_ratio: float
    semitones: int | None
    start_a: float
    start_b: float
    align_fine_ms: float
    bpm_a_section: float
    bpm_b_section: float
    lock: float
    sync: dict[str, Any] | None
    quantized: bool
    sync_unquantized: dict[str, Any] | None
    phrases: Any | None
    b_sections: list[str]
    a_sections: list[str]
    key_source: str
    engine: str
    wav: str
    mp3: str | None
