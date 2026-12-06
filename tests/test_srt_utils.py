from gemini_full_video_editor.srt_utils import format_timestamp, parse_srt, parse_srt_timestamp

SAMPLE = """1
00:00:00,000 --> 00:00:02,000
Xin chào

2
00:00:02,500 --> 00:00:04,000
thế giới
"""


def test_parse_srt():
    cues = parse_srt(SAMPLE)
    assert [c.text for c in cues] == ["Xin chào", "thế giới"]
    assert cues[1].start == 2.5


def test_timestamp_round_trip():
    assert parse_srt_timestamp("01:02:03,456") == 3723.456
    assert format_timestamp(3723.456, srt=True) == "01:02:03,456"
