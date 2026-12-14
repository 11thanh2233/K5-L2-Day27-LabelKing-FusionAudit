"""Phép thử ngược: gieo lỗi đã biết vào bản sao một sequence sạch, chạy bộ luật của nhóm, đo tỉ lệ bắt theo độ lớn.

  python ket-qua/tinh-nang/phep_thu_nguoc.py --seq data/sequence_02 --thresholds ket-qua/thresholds.yaml --out ket-qua/tinh-nang/thu_nguoc.csv

Bản sao ghi vào thư mục tạm của hệ điều hành, không đụng data/. Mỗi ca chỉ gieo một lỗi, từ frame 10 nếu không nói khác.
  calib    : xoay cam_to_velo của một camera (rotate_camera) = calib log sai so với ảnh
  sync     : detection 2D của một camera lấy từ cuboid xe chạy dời v·Δt (ảnh chụp trễ Δt), + nhiễu 1 px
  size     : l của một track nhân (1 + p)
  yaw      : yaw + 180° trong 3 frame
  idswap   : hai track xe chạy đổi track_id cho nhau
  ghost    : thêm một cuboid trên mặt đường trống, dài n frame
  float    : đáy cuboid nâng lên dz mét
  offbox   : cuboid dời ngang 3 m khỏi xe trong 3 frame
"""
import argparse
import csv
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
sys.path.insert(0, str(HERE))
from day27_geometry import project_box, rotate_camera, velo_to_cam  # noqa: E402
from fusion_checks_l2 import DEFAULTS, RULES, load_context  # noqa: E402
import luat_nhanh_b  # noqa: E402,F401  (đăng ký ground_contact, points_drop)

FAMILY = {"calib": {"calib_step"}, "sync": {"moving_only"}, "size": {"size_drift", "size_plausible"},
          "yaw": {"yaw_flip"}, "idswap": {"implied_speed"}, "ghost": {"no_support", "points_drop"},
          "float": {"ground_contact"}, "offbox": {"points_drop", "no_support", "implied_speed"}}
START = 10


def cases():
    for cam in ("cam01", "cam03", "cam05"):
        for deg in (0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0):
            yield "calib", deg, {"cam": cam}
        for lag in (0.05, 0.1, 0.15, 0.2):
            yield "sync", lag, {"cam": cam}
    for tid in (1, 4, 7, 9):
        for p in (0.05, 0.08, 0.12, 0.15, 0.25):
            yield "size", p, {"track": tid}
        yield "yaw", 180, {"track": tid}
        for dz in (0.2, 0.4):
            yield "float", dz, {"track": tid}
        yield "offbox", 3.0, {"track": tid}
    yield "idswap", 1, {"pair": (7, 9)}
    yield "idswap", 1, {"pair": (8, 10)}
    for n in (1, 2, 3, 5):
        yield "ghost", n, {"xy": (40.0, 0.0)}


def inject(src, dst, kind, mag, where):
    shutil.copytree(src, dst)
    labels = json.loads((dst / "labels.json").read_text(encoding="utf-8"))
    calib = json.loads((dst / "calib_log.json").read_text(encoding="utf-8"))
    dets = json.loads((dst / "detections_2d.json").read_text(encoding="utf-8"))
    frames = labels["frames"]
    truth = {"track": "", "cam": "", "from": START, "to": len(frames) - 1}
    if kind == "calib":
        mounts = calib["cam_to_velo_by_frame"][where["cam"]]
        for f in range(START, len(mounts)):
            mounts[f] = rotate_camera(mounts[f], mag).tolist()
        truth["cam"] = where["cam"]
    elif kind == "sync":
        cam, rng = where["cam"], np.random.default_rng(0)
        pos = {(o["track_id"], fr["frame"]): (o["x"], o["y"]) for fr in frames for o in fr["objects"]}
        ext = lambda f: velo_to_cam(calib["cam_to_velo_by_frame"][cam][f])  # noqa: E731
        for fr, dfr in zip(frames, dets["frames"]):
            f, boxes = fr["frame"], []
            for o in fr["objects"]:
                a, b = pos.get((o["track_id"], f - 1)), pos.get((o["track_id"], f + 1))
                if a and b:
                    v = ((b[0] - a[0]) / 0.2, (b[1] - a[1]) / 0.2)
                else:
                    v = (0.0, 0.0)
                moved = {**o, "x": o["x"] + v[0] * mag, "y": o["y"] + v[1] * mag} if math.hypot(*v) > 2 else o
                box = project_box(moved, calib["intrinsic"][cam], ext(f), calib["image_size"])
                if box is not None:
                    boxes.append((np.array(box) + rng.normal(0, 1, 4)).round(1).tolist())
            dfr["cameras"][cam] = boxes
        truth.update(cam=cam, **{"from": 0})
    elif kind == "idswap":
        a, b = where["pair"]
        for fr in frames[START:]:
            for o in fr["objects"]:
                o["track_id"] = {a: b, b: a}.get(o["track_id"], o["track_id"])
        truth["track"] = f"{a}|{b}"
    elif kind == "ghost":
        for fr in frames[START:START + mag]:
            fr["objects"].append({"track_id": 99, "x": where["xy"][0], "y": where["xy"][1], "z": -1.05,
                                  "l": 4.5, "w": 1.8, "h": 1.5, "yaw": 0.0})
        truth.update(track="99", to=START + mag - 1)
    else:
        tid = where["track"]
        truth["track"] = str(tid)
        span = frames[START:START + 3] if kind in ("yaw", "offbox") else frames[START:]
        if kind in ("yaw", "offbox"):
            truth["to"] = START + 2
        for fr in span:
            for o in fr["objects"]:
                if o["track_id"] != tid:
                    continue
                if kind == "size":
                    o["l"] *= 1 + mag
                elif kind == "yaw":
                    o["yaw"] += math.pi
                elif kind == "float":
                    o["z"] += mag
                elif kind == "offbox":
                    o["y"] += mag
    (dst / "labels.json").write_text(json.dumps(labels), encoding="utf-8")
    (dst / "calib_log.json").write_text(json.dumps(calib), encoding="utf-8")
    (dst / "detections_2d.json").write_text(json.dumps(dets), encoding="utf-8")
    return truth


def caught(flags, kind, truth):
    hits = []
    for fl in flags:
        if fl["rule"] not in FAMILY[kind]:
            continue
        if truth["cam"] and fl["cam"] != truth["cam"]:
            continue
        if truth["track"] and str(fl["track_id"]) not in truth["track"].split("|"):
            continue
        if int(fl["frame_to"]) >= truth["from"] and int(fl["frame_from"]) <= truth["to"]:
            hits.append(fl)
    return hits


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seq", required=True)
    parser.add_argument("--thresholds", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    th = {**DEFAULTS, **(yaml.safe_load(Path(args.thresholds).read_text(encoding="utf-8")) or {})}
    rules = th["rules_on"] + th.get("rules_b", [])
    src = Path(args.seq)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (kind, mag, where) in enumerate(cases()):
            dst = Path(tmp) / f"case_{i:03d}" / src.name
            truth = inject(src, dst, kind, mag, where)
            ctx = load_context(dst, th)
            flags = [f for name in rules for f in RULES[name](ctx)]
            hits = caught(flags, kind, truth)
            other = len(flags) - len(hits)
            rows.append({"kind": kind, "magnitude": mag, "where": truth["cam"] or truth["track"],
                         "frames": f"{truth['from']}-{truth['to']}", "caught": "yes" if hits else "no",
                         "flag_frames": ";".join(f"{h['frame_from']}-{h['frame_to']}" for h in hits),
                         "other_flags": other})
            shutil.rmtree(dst.parent)
            print(rows[-1])
    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {}
    for r in rows:
        key = (r["kind"], r["magnitude"])
        hit, tot = summary.get(key, (0, 0))
        summary[key] = (hit + (r["caught"] == "yes"), tot + 1)
    for (kind, mag), (hit, tot) in summary.items():
        print(f"{kind:7s} {mag:>5}: {hit}/{tot}")


if __name__ == "__main__":
    main()
