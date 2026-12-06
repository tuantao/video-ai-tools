from gemini_full_video_editor.silence_trim import (
    TrimOptions, parse_silences, plan_cuts, resolve_layout,
    LAYOUT_AUTO, LAYOUT_ORIGINAL, LAYOUT_VERTICAL_BLUR,
)


def test_parse_silences_with_trailing_silence():
    log = "silence_start: 2.0\nsilence_end: 5.0 | silence_duration: 3.0\nsilence_start: 10.0\n"
    assert parse_silences(log, 12.0) == [(2.0, 5.0), (10.0, 12.0)]


def test_plan_cuts_keeps_gap_and_edges_by_default():
    plan = plan_cuts([(2.0, 5.0), (7.0, 8.0), (10.0, 12.0)], 12.0, TrimOptions(), fps=30.0)
    assert plan.cuts == [(2.1, 4.9), (7.1, 7.9)]
    assert abs(plan.new_duration - 8.4) < 1e-9


def test_plan_cuts_trim_edges():
    plan = plan_cuts([(0.0, 1.0), (10.0, 12.0)], 12.0, TrimOptions(trim_edges=True), fps=30.0)
    # Edge silences are shortened too, leaving half the keep-gap at each end.
    assert plan.cuts == [(0.0, 0.9), (10.1, 12.0)]
    assert abs(plan.new_duration - 9.2) < 1e-9


def test_resolve_layout_auto():
    assert resolve_layout(LAYOUT_AUTO, 45.0, 60) == LAYOUT_VERTICAL_BLUR
    assert resolve_layout(LAYOUT_AUTO, 90.0, 60) == LAYOUT_ORIGINAL
