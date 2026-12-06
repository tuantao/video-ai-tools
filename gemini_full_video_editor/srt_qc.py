"""SRT quality checks added in the TaoF fork.

Pure functions only: no GUI, no network. Used by the CLI below and covered
by tests/test_srt_qc.py so subtitle problems are caught before rendering
or uploading instead of after.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence

from .models import Cue
from .srt_utils import read_srt

MAX_CPS = 21.0        # characters per second a viewer can comfortably read
MAX_LINE_CHARS = 42   # per displayed line, common subtitle guideline
MIN_CUE_SECONDS = 0.8
MAX_CUE_SECONDS = 7.0


@dataclass(frozen=True)
class QcIssue:
    cue_id: int
    kind: str
    detail: str


def check_cues(cues: Sequence[Cue]) -> list[QcIssue]:
    issues: list[QcIssue] = []
    previous: Cue | None = None
    for cue in cues:
        duration = cue.end - cue.start
        text = " ".join(cue.text.split())
        if previous is not None and cue.start < previous.end:
            issues.append(QcIssue(cue.id, "overlap",
                                  f"bắt đầu {cue.start:.3f}s trước khi cue {previous.id} kết thúc {previous.end:.3f}s"))
        if duration < MIN_CUE_SECONDS:
            issues.append(QcIssue(cue.id, "too_short", f"chỉ hiện {duration:.2f}s"))
        if duration > MAX_CUE_SECONDS:
            issues.append(QcIssue(cue.id, "too_long", f"hiện tới {duration:.2f}s"))
        if duration > 0 and len(text) / duration > MAX_CPS:
            issues.append(QcIssue(cue.id, "too_fast",
                                  f"{len(text) / duration:.1f} ký tự/giây (ngưỡng {MAX_CPS:.0f})"))
        for line in cue.text.splitlines() or [text]:
            if len(line.strip()) > MAX_LINE_CHARS:
                issues.append(QcIssue(cue.id, "long_line",
                                      f"dòng {len(line.strip())} ký tự (ngưỡng {MAX_LINE_CHARS})"))
                break
        if not text:
            issues.append(QcIssue(cue.id, "empty", "cue không có chữ"))
        previous = cue
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra chất lượng file SRT (không sửa file).")
    parser.add_argument("srt", type=Path)
    parser.add_argument("--json", action="store_true", help="in kết quả dạng JSON")
    args = parser.parse_args(argv)
    try:
        cues, encoding, _ = read_srt(args.srt)
    except OSError as exc:
        print(f"Không đọc được {args.srt}: {exc}", file=sys.stderr)
        return 2
    issues = check_cues(cues)
    if args.json:
        print(json.dumps({"file": str(args.srt), "encoding": encoding,
                          "cues": len(cues), "issues": [asdict(i) for i in issues]},
                         ensure_ascii=False, indent=2))
    else:
        print(f"{args.srt}: {len(cues)} cue, mã hoá {encoding}, {len(issues)} vấn đề")
        for issue in issues:
            print(f"  cue {issue.cue_id} [{issue.kind}] {issue.detail}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
