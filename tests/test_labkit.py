"""Kiểm labkit trên hồ sơ giả trong thư mục tạm. Chạy: python tests/test_labkit.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from labkit.__main__ import check_submission  # noqa: E402


def fill(out):
    for name in ("team.md", "check_report.md", "decision.md", "present.pdf"):
        (out / name).write_text("x\n", encoding="utf-8")
    th = (ROOT / "templates/thresholds.yaml").read_text(encoding="utf-8")
    (out / "thresholds.yaml").write_text(th.replace("# lý do:", "# lý do: phân bố bốn sequence"), encoding="utf-8")
    flags = (ROOT / "templates/flags.csv").read_text(encoding="utf-8")
    for i in range(1, 5):
        (out / f"track_health_0{i}.csv").write_text("seq,track_id\n", encoding="utf-8")
        (out / f"flags_0{i}.csv").write_text(flags, encoding="utf-8")
    (out / "flags_holdout.csv").write_text(flags, encoding="utf-8")
    audit = (ROOT / "templates/audit_log.csv").read_text(encoding="utf-8")
    (out / "audit_log.csv").write_text(audit + "sequence_01,8,3,cam03,P3,calib_step,lệch 20px\n", encoding="utf-8")
    qc = (ROOT / "templates/qc6.csv").read_text(encoding="utf-8").splitlines()[0]
    (out / "qc6.csv").write_text(qc + "\nsequence_01,cam03,8,khong,3,1,SNS,Hold,hiệu chuẩn lại cam03\n", encoding="utf-8")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        assert any("team.md" in p for p in check_submission(out, "team"))
        fill(out)
        problems = check_submission(out, "submit")
        assert not [p for p in problems if "commit" not in p], problems
        audit = out / "audit_log.csv"
        audit.write_text(audit.read_text(encoding="utf-8") + "sequence_01,9,3,cam03,P3,x,y\n" * 3, encoding="utf-8")
        assert any("track 3" in p for p in check_submission(out, "flags"))
        th = out / "thresholds.yaml"
        th.write_text(th.read_text(encoding="utf-8").replace("calib_deg: 0.5", "calib_deg: 0.8"), encoding="utf-8")
        assert any("calib_deg" in p for p in check_submission(out, "thresholds"))
    r = subprocess.run([sys.executable, "-m", "labkit", "--help"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    print("test_labkit: OK")


if __name__ == "__main__":
    main()
