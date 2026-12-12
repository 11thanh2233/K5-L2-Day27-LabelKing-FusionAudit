"""Kiểm cấu trúc hồ sơ Day 27 theo mốc, hoặc in bảng sức khỏe track của một sequence."""

import argparse
import csv
from pathlib import Path
import re
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
PRACTICE = tuple(f"sequence_0{i}" for i in range(1, 5))
VERDICTS = {"Release", "Hold", "Rework"}
CAUSES = {"LBL", "MDL", "SNS", "PRC"}
SYNC = {"co", "khong", "chua_kiem"}
BUDGET, PER_TRACK, PER_SEQ = 30, 3, 10
REQUIRED_TH = ("calib_min_frames", "size_cv", "yaw_jump_deg", "v_max_car_ms", "no_support_frames", "moving_px")
FORBIDDEN = re.compile(r"(\.(bin|pcd|jpe?g|png|zip|xml)$|manifest|credentials|answer_key|(^|/)coach_)", re.I)
# README figures captured from public PandaSet data; they ship with the template.
README_IMAGES = {"docs/images/cvat/mot-frame-cvat-3d.png", "docs/images/cvat/ba-camera-cung-thoi-diem.png"}
REPORT_RE = re.compile(r"^([A-Za-z0-9]+)_[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*\.md$")
CHECKPOINTS = {
    "team": (),
    "thresholds": ("thresholds.yaml",) + tuple(f"track_health_0{i}.csv" for i in range(1, 5)),
    "flags": tuple(f"flags_0{i}.csv" for i in range(1, 5)) + ("audit_log.csv", "check_report.md"),
    "holdout": ("flags_holdout.csv",),
    "submit": ("qc6.csv", "decision.md", "present.pdf"),
}
ORDER = tuple(CHECKPOINTS)


def fields(name):
    with (ROOT / "templates" / name).open(newline="", encoding="utf-8") as handle:
        return next(csv.reader(handle))


def read_rows(path, name, problems):
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle, strict=True)
            missing = set(fields(name)) - set(reader.fieldnames or [])
            if missing:
                raise ValueError(f"thiếu cột {sorted(missing)}")
            rows = list(reader)
        if any(None in r or None in r.values() for r in rows):
            raise ValueError("có dòng sai số cột")
        return rows
    except (OSError, ValueError, csv.Error) as exc:
        problems.append(f"{path.name}: {exc}")
        return None


def has_md_placeholder(txt):
    for line in txt.splitlines():
        s = line.strip()
        if s == "..." or re.search(r":\s*\.\.\.\s*$", s) or re.match(r"^\d+\.\s*\.\.\.\s*$", s):
            return True
        if s.startswith("|") and any(c.strip() == "..." for c in s.strip("|").split("|")):
            return True
    return False


def parse_team_mssvs(team_path):
    """Đọc bảng thành viên trong TEAM.md, trả về danh sách MSSV đã điền."""
    mssvs = []
    header_idx = None
    for line in team_path.read_text(encoding="utf-8-sig").splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", c or "-") for c in cells):
            continue
        if header_idx is None:
            for idx, col in enumerate(cells):
                if col.lower() == "mssv":
                    header_idx = idx
                    break
            continue
        if header_idx < len(cells):
            val = cells[header_idx].strip()
            if val and val != "..." and not val.startswith("<") and re.fullmatch(r"[A-Za-z0-9]+", val):
                mssvs.append(val)
    return mssvs


def check_team(root, problems):
    path = root / "TEAM.md"
    if not (path.is_file() and path.stat().st_size):
        problems.append("thiếu hoặc trống TEAM.md ở thư mục gốc")
        return []
    txt = path.read_text(encoding="utf-8-sig")
    if any(tok in txt for tok in ("<TenNhom>", "<Level>", "<HoVaTen>", "Kn-L")) or has_md_placeholder(txt):
        problems.append("TEAM.md: vẫn còn placeholder mẫu (<Level>, <TenNhom>, '...'; hãy điền đủ thông tin nhóm, bảng thành viên và mục T1)")
    mssvs = parse_team_mssvs(path)
    if len(mssvs) < 4:
        problems.append(f"TEAM.md: mới đọc được {len(mssvs)} MSSV hợp lệ trong bảng thành viên (cần nhóm 4–5 người)")
    return mssvs


def check_thresholds(out, problems):
    path = out / "thresholds.yaml"
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        problems.append(f"thresholds.yaml: {exc}")
        return
    if doc.get("calib_deg", 0.5) != 0.5:
        problems.append("thresholds.yaml: calib_deg là tiêu chí lô 0.5, không đổi")
    lines = {l.split(":")[0].strip(): l for l in path.read_text(encoding="utf-8").splitlines() if ":" in l}
    for key in REQUIRED_TH:
        if key not in doc:
            problems.append(f"thresholds.yaml: thiếu {key}")
        elif not re.search(r"#\s*lý do:\s*\S", lines.get(key, "")):
            problems.append(f"thresholds.yaml: {key} chưa có lý do sau '# lý do:'")


def check_audit(out, problems):
    rows = read_rows(out / "audit_log.csv", "audit_log.csv", problems)
    if rows is None:
        return
    if len(rows) > BUDGET:
        problems.append(f"audit_log.csv: {len(rows)} lượt, quỹ là {BUDGET}")
    per_track, per_seq = {}, {}
    for i, row in enumerate(rows, 2):
        if not row["track_id"].strip() or not row["reason"].strip() or not row["finding"].strip():
            problems.append(f"audit_log.csv dòng {i}: mỗi lượt cần đủ track_id, reason và finding")
        key = (row["seq"], row["track_id"])
        per_track[key] = per_track.get(key, 0) + 1
        per_seq[row["seq"]] = per_seq.get(row["seq"], 0) + 1
    problems += [f"audit_log.csv: {s} track {t} dùng {n} lượt (tối đa {PER_TRACK})"
                 for (s, t), n in per_track.items() if n > PER_TRACK]
    problems += [f"audit_log.csv: {s} dùng {n} lượt (tối đa {PER_SEQ})" for s, n in per_seq.items() if n > PER_SEQ]


def check_flags_file(path, problems):
    if not path.is_file():
        return
    rows = read_rows(path, "flags.csv", problems) or []
    for i, row in enumerate(rows, 2):
        if row["checked"] not in {"", "yes", "no"} or row["correct"] not in {"", "yes", "no"}:
            problems.append(f"{path.name} dòng {i}: checked/correct là yes, no hoặc để trống")


def check_flags(out, problems):
    for name in CHECKPOINTS["flags"][:4]:
        check_flags_file(out / name, problems)


def check_qc6(out, problems):
    rows = read_rows(out / "qc6.csv", "qc6.csv", problems)
    if rows is None:
        return
    if not rows:
        problems.append("qc6.csv: chưa có dòng camera × sequence nào")
    for i, row in enumerate(rows, 2):
        if row["verdict"] not in VERDICTS:
            problems.append(f"qc6.csv dòng {i}: verdict là Release, Hold hoặc Rework")
        if row["sync_signature"] not in SYNC:
            problems.append(f"qc6.csv dòng {i}: sync_signature là co, khong hoặc chua_kiem")
        rc = row["main_root_cause"].strip()
        if row["verdict"] == "Rework" or (row["verdict"] == "Hold" and row["sync_signature"] != "chua_kiem"):
            if rc not in CAUSES:
                problems.append(f"qc6.csv dòng {i}: Hold/Rework đã kiểm cần main_root_cause LBL/MDL/SNS/PRC")
        elif row["verdict"] == "Hold" and row["sync_signature"] == "chua_kiem":
            if rc not in (CAUSES | {"", "chua_kiem"}):
                problems.append(f"qc6.csv dòng {i}: Hold chưa kiểm để trống main_root_cause hoặc ghi chua_kiem")
        if row["verdict"] != "Release" and not row["condition"].strip():
            problems.append(f"qc6.csv dòng {i}: Hold/Rework cần điều kiện")


def check_reports(root, mssvs, problems):
    team_dir = root / "report/team"
    gr = team_dir / "group_report.md"
    if not (gr.is_file() and gr.stat().st_size):
        problems.append("thiếu hoặc trống report/team/group_report.md")
    else:
        if has_md_placeholder(gr.read_text(encoding="utf-8-sig")):
            problems.append("report/team/group_report.md: vẫn còn chỗ đánh dấu '...' chưa điền")
    found_mssvs = {}
    if team_dir.is_dir():
        for p in sorted(team_dir.glob("*.md")):
            if p.name in ("group_report.md", "README.md", "MSSV_HoTen.md"):
                continue
            m = REPORT_RE.match(p.name)
            if not m:
                problems.append(f"report/team/{p.name}: sai mẫu tên <MSSV>_<HoTen>.md")
                continue
            txt = p.read_text(encoding="utf-8-sig")
            if "HoVaTen-MSSV" in txt or has_md_placeholder(txt):
                problems.append(f"report/team/{p.name}: vẫn còn placeholder mẫu chưa điền")
            found_mssvs[m.group(1)] = p
    missing_reports = [m for m in mssvs if m not in found_mssvs]
    if missing_reports:
        problems.append(f"report/team/: thiếu báo cáo cá nhân <MSSV>_<HoTen>.md cho MSSV {missing_reports}")


def tracked_leaks(root=ROOT):
    try:
        files = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [n for n in files.splitlines() if FORBIDDEN.search(n) and n not in README_IMAGES]


def check_submission(out, checkpoint, root=ROOT):
    problems = []
    mssvs = []
    for cp in ORDER[:ORDER.index(checkpoint) + 1]:
        for name in CHECKPOINTS[cp]:
            path = out / name
            if not (path.is_file() and path.stat().st_size):
                problems.append(f"thiếu hoặc trống {name}")
        if cp == "team":
            mssvs = check_team(root, problems)
        if cp == "thresholds" and (out / "thresholds.yaml").is_file():
            check_thresholds(out, problems)
        if cp == "flags":
            check_flags(out, problems)
            if (out / "audit_log.csv").is_file():
                check_audit(out, problems)
        if cp == "holdout":
            check_flags_file(out / "flags_holdout.csv", problems)
        if cp == "submit":
            if (out / "qc6.csv").is_file():
                check_qc6(out, problems)
            check_reports(root, mssvs, problems)
    problems += [f"không commit dữ liệu hay tệp coach: {n}" for n in tracked_leaks(root)]
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", choices=ORDER, default="submit")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "ket-qua")
    parser.add_argument("--health", metavar="SEQ", help="in bảng sức khỏe track của một sequence, ví dụ sequence_01")
    parser.add_argument("--pack", type=Path, default=ROOT / "data", help="thư mục giải nén gói của coach")
    parser.add_argument("--thresholds", type=Path, default=SCRIPTS / "thresholds.yaml")
    args = parser.parse_args()
    if args.health:
        seq_name = args.health.rstrip("/\\")
        out = args.out_dir / f"track_health_{seq_name[-2:]}.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        code = subprocess.call([sys.executable, str(SCRIPTS / "fusion_checks_l2.py"), "--seq", str(args.pack / seq_name),
                                "--thresholds", str(args.thresholds), "--health", str(out)])
        if code == 0:
            print(f"-> {out}")
        return code
    problems = check_submission(args.out_dir, args.checkpoint, root=ROOT)
    for issue in problems:
        print(f"✗ {issue}", file=sys.stderr)
    if problems:
        return 1
    print(f"Đủ cấu trúc hồ sơ ở mốc {args.checkpoint}. Coach chấm nội dung, labkit chỉ soát hồ sơ.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
