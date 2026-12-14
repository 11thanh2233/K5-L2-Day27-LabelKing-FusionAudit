"""Nhánh B/C: bảng xe đỗ / xe chạy theo camera, CUSUM tìm frame bắt đầu lệch, hồi quy residual theo tốc độ,
ước lượng độ trễ Δt bằng cách dời cuboid xe chạy theo vận tốc rồi chiếu lại.

  python ket-qua/tinh-nang/nhanh_c.py --seqs 01 02 03 04 --thresholds ket-qua/thresholds.yaml --out ket-qua/tinh-nang/nhanh_c.csv

CUSUM chạy trên chuỗi z_f = (residual trung vị của camera ở frame f - mu) / sigma, với mu, sigma lấy
robust (trung vị, 1.4826·MAD) từ mọi camera×frame của sequence; S_f = max(0, S_{f-1} + z_f - k), báo khi S_f > h.
Frame bắt đầu = frame cuối cùng S còn bằng 0 trước khi báo, cộng 1.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from day27_geometry import project_box, velo_to_cam  # noqa: E402
from fusion_checks_l2 import DEFAULTS, load_context  # noqa: E402

K_CUSUM, H_CUSUM = 1.0, 8.0


def cusum(series, mu, sigma):
    s, last_zero = 0.0, -1
    for f, x in series:
        s = max(0.0, s + (x - mu) / sigma - K_CUSUM)
        if s == 0:
            last_zero = f
        if s > H_CUSUM:
            return last_zero + 1, f
    return None, None


def lag_estimate(ctx, cam, frames):
    """Δt (s) làm residual trung vị của xe chạy nhỏ nhất khi dời cuboid một đoạn v·Δt."""
    calib, size = ctx["calib"], ctx["calib"]["image_size"]
    vel = {}
    for tid, rows in ctx["tracks"].items():
        for a, b in zip(rows, rows[1:]):
            vel[(tid, b["frame"])] = ((b["x"] - a["x"]) / (b["t"] - a["t"]), (b["y"] - a["y"]) / (b["t"] - a["t"]))
    best = None
    for dt in np.arange(-0.5, 0.501, 0.01):
        px = []
        for frame in ctx["labels"]:
            f = frame["frame"]
            if f not in frames:
                continue
            ext = velo_to_cam(calib["cam_to_velo_by_frame"][cam][f])
            dets = np.array(ctx["dets"][f].get(cam) or np.zeros((0, 4)))
            if not len(dets):
                continue
            centres = (dets[:, :2] + dets[:, 2:]) / 2
            for o in frame["objects"]:
                if ctx["speeds"][o["track_id"]] <= ctx["th"]["moving_speed_ms"]:
                    continue
                vx, vy = vel.get((o["track_id"], f), vel.get((o["track_id"], f + 1), (0, 0)))
                box = project_box({**o, "x": o["x"] + vx * dt, "y": o["y"] + vy * dt}, calib["intrinsic"][cam], ext, size)
                if box is None:
                    continue
                c = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])
                if 0 <= c[0] <= size[0] and 0 <= c[1] <= size[1]:
                    d = np.linalg.norm(centres - c, axis=1).min()
                    if d <= ctx["th"]["match_gate_px"]:
                        px.append(d)
        if px and (best is None or np.median(px) < best[1]):
            best = (round(float(dt), 2), float(np.median(px)))
    return best


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seqs", nargs="+", default=["01", "02", "03", "04"])
    parser.add_argument("--pack", default="data")
    parser.add_argument("--thresholds", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    th = {**DEFAULTS, **(yaml.safe_load(Path(args.thresholds).read_text(encoding="utf-8")) or {})}
    rows = []
    for s in args.seqs:
        ctx = load_context(Path(args.pack) / f"sequence_{s}", th)
        res = ctx["residuals"]
        cams = list(ctx["calib"]["intrinsic"])
        per = {(c, f): np.median([r["px"] for r in res if r["cam"] == c and r["frame"] == f])
               for c in cams for f in range(len(ctx["labels"])) if any(r["cam"] == c and r["frame"] == f for r in res)}
        vals = np.array(list(per.values()))
        mu = float(np.median(vals))
        sigma = float(1.4826 * np.median(np.abs(vals - mu))) or 1.0
        for cam in cams:
            series = sorted((f, v) for (c, f), v in per.items() if c == cam)
            onset, alarm = cusum(series, mu, sigma)
            obs = [r for r in res if r["cam"] == cam and (onset is None or r["frame"] >= onset)]
            parked = [r["px"] for r in obs if not r["moving"]]
            moving = [r["px"] for r in obs if r["moving"]]
            speed = np.array([ctx["speeds"][r["track_id"]] for r in obs])
            px = np.array([r["px"] for r in obs])
            a, b = np.polyfit(speed, px, 1) if len(obs) > 2 else (np.nan, np.nan)
            lag = lag_estimate(ctx, cam, {r["frame"] for r in obs}) if np.median(moving) - np.median(parked) > th["moving_px"] else None
            rows.append({"seq": f"sequence_{s}", "cam": cam, "cusum_onset": "" if onset is None else onset,
                         "cusum_alarm": "" if alarm is None else alarm, "n_obs": len(obs),
                         "parked_px": round(float(np.median(parked)), 1), "n_parked": len(parked),
                         "moving_px": round(float(np.median(moving)), 1), "n_moving": len(moving),
                         "slope_px_per_ms": round(float(a), 2), "intercept_px": round(float(b), 1),
                         "lag_s": "" if lag is None else lag[0], "lag_residual_px": "" if lag is None else round(lag[1], 1)})
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
