#!/usr/bin/env python3
"""Kiểm Python, các script của Day 27, gói dữ liệu của coach và CVAT local (tùy chọn)."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
SCRIPTS = ("fusion_checks_l2.py", "build_cvat_task.py", "push_cvat_labels.py")
SEQ_FILES = ("labels.json", "calib_log.json", "detections_2d.json")


def cvat_version(url):
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.netloc or parts.query or parts.fragment:
        raise ValueError("cần địa chỉ dạng http://localhost:8080")
    with urlopen(url.rstrip("/") + "/api/server/about", timeout=5) as response:
        return json.load(response).get("version", "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, help="thư mục chứa sequence_01 … sequence_04 giải nén từ zip coach")
    parser.add_argument("--cvat-url", help="địa chỉ CVAT local, chưa cần đăng nhập")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.exit(1, "Cần Python 3.10 trở lên.\n")
    problems = []
    for script in SCRIPTS:
        result = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts" / script), "--help"],
                                capture_output=True, text=True, encoding="utf-8")
        if result.returncode:
            lines = result.stderr.strip().splitlines()
            problems.append(f"{script}: {lines[-1] if lines else result.returncode}")
    if args.data:
        seqs = sorted(p for p in args.data.glob("sequence_0*") if p.is_dir())
        if not seqs:
            problems.append(f"{args.data} không có thư mục sequence_0N.")
        for seq in seqs:
            missing = [f for f in SEQ_FILES if not (seq / f).is_file()]
            if missing or not any((seq / "lidar").glob("*.pcd")):
                problems.append(f"{seq.name} thiếu {missing or 'lidar/*.pcd'}")
        if (args.data / "coach").exists():
            problems.append("gói có thư mục coach/: dừng lại và báo coach")
    if args.cvat_url:
        try:
            __import__("cvat_sdk")
        except ImportError:
            problems.append("thiếu cvat-sdk để đẩy cuboid lên CVAT (chạy: python -m pip install -r requirements.txt)")
        try:
            version = cvat_version(args.cvat_url)
            major_minor = tuple(int(x) for x in version.split(".")[:2])
            if major_minor < (2, 84):
                problems.append(f"CVAT {version} chưa chiếu cuboid lên ảnh; chạy bash scripts/upgrade_cvat.sh <thư-mục-cvat>")
        except (URLError, OSError, ValueError) as exc:
            problems.append(f"chưa xác minh được CVAT: {exc}")
    for issue in problems:
        print(f"✗ {issue}", file=sys.stderr)
    if problems:
        parser.exit(1, "Chưa sẵn sàng. Cài phụ thuộc: python -m pip install -r requirements.txt\n")
    print("Sẵn sàng.")
    if not (args.data and args.cvat_url):
        print("Kiểm thêm: --data data --cvat-url http://localhost:8080")


if __name__ == "__main__":
    main()
