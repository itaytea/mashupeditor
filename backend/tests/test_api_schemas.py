"""Contract tests: read endpoints return payloads that fit app/schemas.py."""

import pytest

from app import db, spotify
from app.schemas import (
    ConfigResponse, Draft, JobRow, PairsResponse, PlaylistResponse, TrackRow,
)
from tests.conftest import make_track

DRAFT_RESULT = {
    "draft_id": "abc123", "a": 1, "b": 2, "title": "A (vocals) × B (instrumental)",
    "duration": 60.0, "stretch": 1.0123, "tempo_ratio": 1.0, "semitones": 2,
    "start_a": 12.5, "start_b": 30.0, "align_fine_ms": -4.5, "bpm_a_section": 120.0,
    "bpm_b_section": 122.0, "lock": 0.91,
    "sync": {"offset_ms": 3.0, "wander_ms": 8.0, "lock": 0.9, "corr": 0.8},
    "quantized": False, "sync_unquantized": None, "phrases": None,
    "b_sections": ["verse", "chorus"], "a_sections": ["verse"],
    "key_source": "whole songs", "engine": "librosa", "wav": "draft.wav", "mp3": None,
}


def add_track(tmp_path, name, **over):
    f = tmp_path / f"{name}.mp3"
    f.write_bytes(b"x")
    return db.upsert_track(make_track(f, title=name, **over))


@pytest.fixture
def seeded(client, tmp_path, monkeypatch):
    """Two owned tracks, one broken file, and a playlist with one unowned row."""
    add_track(tmp_path, "Alpha", artist="Ann", bpm=120.0, key_pc=0, mode="major",
              key_name="C major", camelot="8B")
    add_track(tmp_path, "Beta", artist="Bob", bpm=122.0, key_pc=7, mode="major",
              key_name="G major", camelot="9B")
    add_track(tmp_path, "Broken", bpm=None, key_pc=None, mode=None, key_name=None,
              camelot=None, key_confidence=None, duration=None, error="decode failed")
    monkeypatch.setattr(spotify, "fetch_playlist", lambda url: {
        "id": "pl1", "name": "Mix",
        "tracks": [
            {"spotify_id": "s1", "title": "Alpha", "artists": ["Ann"], "duration_ms": 1000},
            {"spotify_id": "s2", "title": "Beta", "artists": ["Bob"], "duration_ms": 1000},
            {"spotify_id": None, "title": "Zzzz Unknown", "artists": ["Nobody"],
             "duration_ms": None},
        ],
    })
    assert client.post("/api/playlist", json={"url": "pl1"}).status_code == 200
    return client


def test_config(client):
    ConfigResponse.model_validate(client.get("/api/config").json())


def test_library_empty_and_populated(client, tmp_path):
    assert client.get("/api/library").json() == []
    add_track(tmp_path, "Alpha")
    add_track(tmp_path, "Broken", bpm=None, key_pc=None, mode=None, key_name=None,
              camelot=None, key_confidence=None, error="decode failed")
    rows = client.get("/api/library").json()
    assert len(rows) == 2
    for row in rows:
        TrackRow.model_validate(row)


def test_playlist_null_before_load(client):
    assert client.get("/api/playlist").json() is None


def test_playlist(seeded):
    pl = PlaylistResponse.model_validate(seeded.get("/api/playlist").json())
    assert [t.title for t in pl.tracks] == ["Alpha", "Beta", "Zzzz Unknown"]
    assert pl.tracks[0].local is not None and pl.tracks[0].entity is not None
    assert pl.tracks[2].local is None and pl.tracks[2].entity is None


def test_playlist_row_with_lookup(seeded):
    from app import songlookup

    row = seeded.get("/api/playlist").json()["tracks"][2]
    db.save_lookup({
        "lookup_key": songlookup.lookup_key(row), "status": "found", "bpm": 100.0,
        "key_pc": 2, "mode": "minor", "key_name": "D minor", "camelot": "7A",
        "source_id": "x", "matched_title": "Zzzz Unknown", "matched_artist": "Nobody",
        "match_score": 0.95, "fetched_at": 1.0,
    })
    pl = PlaylistResponse.model_validate(seeded.get("/api/playlist").json())
    third = pl.tracks[2]
    assert third.lookup is not None and third.lookup_status == "found"
    assert third.entity is not None and third.entity.source == "getsongbpm"
    assert third.entity.key_confidence is None


@pytest.mark.parametrize("query", ["scope=playlist", "scope=library", "scope=library&owned=true"])
def test_pairs(seeded, query):
    body = seeded.get(f"/api/pairs?{query}").json()
    res = PairsResponse.model_validate(body)
    assert res.pairs, "expected at least one ranked pair"
    for p in res.pairs:
        assert p.a in res.tracks and p.b in res.tracks


def test_pairs_empty(client):
    res = PairsResponse.model_validate(client.get("/api/pairs?scope=library").json())
    assert res.pairs == [] and res.tracks == {} and res.total_tracks == 0


def test_jobs_and_drafts(client):
    assert client.get("/api/jobs").json() == []
    assert client.get("/api/drafts").json() == []

    db.create_job("job-done", "draft", {"title": "A × B", "queue": "render"})
    db.update_job("job-done", status="done", progress=1.0, message="done",
                  result=DRAFT_RESULT)
    db.create_job("job-failed", "scan", {"folder": "/nope", "queue": "heavy"})
    db.update_job("job-failed", status="failed", error="boom")
    db.create_job("job-queued", "lookup", {"queue": "heavy"})

    jobs = client.get("/api/jobs").json()
    assert {j["id"] for j in jobs} == {"job-done", "job-failed", "job-queued"}
    for j in jobs:
        JobRow.model_validate(j)
    one = JobRow.model_validate(client.get("/api/jobs/job-failed").json())
    assert one.error == "boom" and one.result is None

    drafts = client.get("/api/drafts").json()
    assert len(drafts) == 1
    d = Draft.model_validate(drafts[0])
    assert d.draft_id == "abc123" and d.mp3 is None
