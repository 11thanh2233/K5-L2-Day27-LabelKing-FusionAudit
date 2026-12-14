"""Nhánh B: chạy 6 luật gốc của scripts/fusion_checks_l2.py cộng 2 luật của nhóm.

  ground_contact : đáy cuboid (z - h/2) lệch khỏi trung vị đáy của các xe cùng frame > ground_tol_m
  points_drop    : số điểm LiDAR trong box < points_drop_ratio × trung vị của chính track, >= points_drop_frames frame liền

Hai luật bật qua khóa `rules_b` trong thresholds.yaml, nên script gốc vẫn đọc được tệp ngưỡng này.

  python ket-qua/tinh-nang/luat_nhanh_b.py --seq data/sequence_01 --thresholds ket-qua/thresholds.yaml --out ket-qua/flags_01.csv
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from day27_geometry import points_in_box, read_pcd_xyz  # noqa: E402
from fusion_checks_l2 import DEFAULTS, RULES, flag, load_context, rule, runs  # noqa: E402


@rule("ground_contact")
def ground_contact(ctx):
    th, out, bad = ctx["th"], [], {}
    for frame in ctx["labels"]:
        objs = frame["objects"]
        if len(objs) < 3:
            continue
        ground = np.median([o["z"] - o["h"] / 2 for o in objs])
        for o in objs:
            if abs(o["z"] - o["h"] / 2 - ground) > th.get("ground_tol_m", 0.3):
                bad.setdefault(o["track_id"], []).append(frame["frame"])
    for tid, frames in bad.items():
        for start, end in runs(frames):
            out.append(flag(ctx, "label", "ground_contact", f"bottom off ground > {th.get('ground_tol_m', 0.3)} m",
                            "", tid, start, end))
    return out


@rule("points_drop")
def points_drop(ctx):
    th, out, clouds = ctx["th"], [], {}
    for tid, rows in ctx["tracks"].items():
        counts = {}
        for row in rows:
            if row["frame"] not in clouds:
                clouds[row["frame"]] = read_pcd_xyz(ctx["dir"] / f"lidar/{row['frame']:06d}.pcd")
            cloud = clouds[row["frame"]]
            counts[row["frame"]] = points_in_box(cloud[cloud[:, 2] > row["z"] - row["h"] / 2 + 0.2], row)
        ref = np.median(list(counts.values()))
        if ref < th["min_points"]:  # cả track không có điểm: việc của no_support
            continue
        bad = [f for f, n in counts.items() if n < th.get("points_drop_ratio", 0.3) * ref]
        for start, end in runs(bad, th.get("points_drop_frames", 2)):
            low = min(counts[f] for f in range(start, end + 1))
            out.append(flag(ctx, "support", "points_drop", f"{low} pts vs median {ref:.0f}", "", tid, start, end))
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seq", required=True)
    parser.add_argument("--thresholds", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    th = {**DEFAULTS, **(yaml.safe_load(Path(args.thresholds).read_text(encoding="utf-8")) or {})}
    ctx = load_context(args.seq, th)
    flags = [f for name in th["rules_on"] + th.get("rules_b", []) for f in RULES[name](ctx)]
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(flag(ctx, "", "", "").keys()))
        writer.writeheader()
        writer.writerows(flags)
    print(f"{ctx['seq']}: {len(flags)} flags -> {args.out}")


if __name__ == "__main__":
    main()
