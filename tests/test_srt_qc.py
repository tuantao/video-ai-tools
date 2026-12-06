from gemini_full_video_editor.models import Cue
from gemini_full_video_editor.srt_qc import check_cues


def test_clean_cues_have_no_issues():
    cues = [Cue(id=1, start=0.0, end=2.0, text="Xin chào"),
            Cue(id=2, start=2.5, end=4.5, text="thế giới")]
    assert check_cues(cues) == []


def test_overlap_and_too_fast_are_flagged():
    cues = [Cue(id=1, start=0.0, end=3.0, text="câu một"),
            Cue(id=2, start=2.0, end=2.5, text="câu này dài quá đọc không kịp đâu nhé")]
    kinds = {issue.kind for issue in check_cues(cues)}
    assert "overlap" in kinds
    assert "too_fast" in kinds
