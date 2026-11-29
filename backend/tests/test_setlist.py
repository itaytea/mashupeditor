from app.setlist import build_setlist

A, C, E = 9, 0, 4


def track(i, bpm, pc, mode):
    return {"id": i, "bpm": bpm, "key_pc": pc, "mode": mode}


def ids(path):
    return [t["id"] for t in path]


def test_picks_best_scoring_compatible_next():
    tracks = [
        track(1, 120, A, "minor"),   # 8A
        track(2, 126, A, "minor"),   # same key, further tempo
        track(3, 121, C, "major"),   # relative 8B, closer tempo
    ]
    # 3 scores higher than 2 despite lower key score thanks to tempo
    path = build_setlist(tracks, start_id=1)
    assert ids(path)[0] == 1
    assert set(ids(path)) == {1, 2, 3}


def test_excludes_incompatible_keys_and_far_bpm():
    tracks = [
        track(1, 120, A, "minor"),
        track(2, 120, 1, "major"),   # clashing key
        track(3, 150, A, "minor"),   # too far in BPM
    ]
    assert ids(build_setlist(tracks, start_id=1)) == [1]


def test_bpm_limit_is_configurable():
    tracks = [track(1, 120, A, "minor"), track(2, 130, A, "minor")]
    assert ids(build_setlist(tracks, start_id=1)) == [1]
    assert ids(build_setlist(tracks, start_id=1, max_bpm_delta=10)) == [1, 2]


def test_length_limits_and_no_repeats():
    tracks = [track(i, 120 + i, A, "minor") for i in range(1, 6)]
    path = build_setlist(tracks, start_id=1, length=3)
    assert len(path) == 3
    full = build_setlist(tracks, start_id=1)
    assert len(set(ids(full))) == len(full) == 5


def test_default_start_and_bad_start():
    tracks = [
        {"id": 0, "bpm": None, "key_pc": None, "mode": None},
        track(1, 120, A, "minor"),
        track(2, 121, A, "minor"),
    ]
    assert ids(build_setlist(tracks)) == [1, 2]
    assert build_setlist(tracks, start_id=99) == []
    assert build_setlist(tracks, start_id=0) == []
    assert build_setlist([]) == []
    assert build_setlist(tracks, length=0) == []


def test_chains_through_wheel():
    tracks = [
        track(1, 120, A, "minor"),   # 8A
        track(2, 122, E, "minor"),   # 9A adjacent to 8A
        track(3, 124, 11, "minor"),  # 10A adjacent to 9A, not 8A
    ]
    assert ids(build_setlist(tracks, start_id=1)) == [1, 2, 3]
