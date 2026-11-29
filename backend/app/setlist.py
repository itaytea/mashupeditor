"""Harmonic setlist ordering: chain tracks into a path where each step is
key-compatible on the Camelot wheel and close in tempo."""

from __future__ import annotations

from .camelot import relation, to_camelot
from .matching import score_pair

# Largest BPM jump allowed between consecutive tracks.
DEFAULT_MAX_BPM_DELTA = 8.0


def _usable(t: dict) -> bool:
    return bool(t.get("bpm")) and t.get("key_pc") is not None and t.get("mode") is not None


def _compatible(a: dict, b: dict, max_bpm_delta: float) -> bool:
    if abs(a["bpm"] - b["bpm"]) > max_bpm_delta:
        return False
    rel = relation(to_camelot(a["key_pc"], a["mode"]), to_camelot(b["key_pc"], b["mode"]))
    return rel is not None


def build_setlist(
    tracks: list[dict],
    start_id=None,
    max_bpm_delta: float = DEFAULT_MAX_BPM_DELTA,
    length: int | None = None,
) -> list[dict]:
    """Greedily order tracks (dicts with id, bpm, key_pc, mode).

    From the current track, the next one is the unvisited track with the best
    score_pair score among those whose Camelot relation is compatible and whose
    BPM is within max_bpm_delta. Ties go to the earlier track in the input.
    Stops when nothing qualifies or `length` tracks are chosen. Tracks without
    BPM or key are skipped. Without start_id, begins at the first usable track;
    an unknown or unusable start_id gives an empty list."""
    pool = [t for t in tracks if _usable(t)]
    if not pool or (length is not None and length <= 0):
        return []
    if start_id is None:
        current = pool[0]
    else:
        current = next((t for t in pool if t["id"] == start_id), None)
        if current is None:
            return []

    path = [current]
    visited = {current["id"]}
    while length is None or len(path) < length:
        best, best_score = None, None
        for t in pool:
            if t["id"] in visited or not _compatible(current, t, max_bpm_delta):
                continue
            s = score_pair(current, t)["score"]
            if best is None or s > best_score:
                best, best_score = t, s
        if best is None:
            break
        path.append(best)
        visited.add(best["id"])
        current = best
    return path
