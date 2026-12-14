"""Cờ lên CVAT: từ flags_0N.csv dựng một task ảnh 2D chỉ gồm các (frame, camera) đáng xem, vẽ sẵn hình chiếu cuboid
dạng rectangle (nhãn `chieu_3D`, thuộc tính track_id) và tạo issue ngay tại vùng bị cờ, nội dung ghi luật + số liệu.
Ghép hai thẻ của thực đơn: "Task chỉ chứa frame nghi ngờ" + "Gắn cờ ngay trong CVAT" (issue chỉ hiện ở job 2D).

  set CVAT_USER=... và CVAT_PASSWORD=...  (không ghi vào tệp)
  python ket-qua/tinh-nang/co_len_cvat.py --seq data/sequence_01 --flags ket-qua/flags_01.csv --group LABELKING
  python ket-qua/tinh-nang/co_len_cvat.py --seq data/sequence_01 --flags ket-qua/flags_01.csv --dry-run   # chỉ in danh sách ảnh

Chọn ảnh cho mỗi cờ:
  cờ theo camera (calib_step, moving_only): frame trước cờ (mốc), frame đầu cờ, frame cuối cờ, trên camera đó
  cờ theo track: frame trước cờ (mốc) và frame đầu cờ, trên camera thấy box của track to nhất; implied_speed lấy thêm frame_to
"""
import argparse
import csv
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from day27_geometry import project_box, velo_to_cam  # noqa: E402


def load(seq):
    labels = {f["frame"]: f["objects"] for f in json.loads((seq / "labels.json").read_text(encoding="utf-8"))["frames"]}
    calib = json.loads((seq / "calib_log.json").read_text(encoding="utf-8"))
    return labels, calib


def boxes(labels, calib, frame, cam, whole=False):
    """Hình chiếu 2D của mọi cuboid; whole=True bỏ box bị cắt mép ảnh."""
    ext = velo_to_cam(calib["cam_to_velo_by_frame"][cam][frame])
    out = {}
    for o in labels[frame]:
        b = project_box(o, calib["intrinsic"][cam], ext, calib["image_size"])
        if b:
            w, h = calib["image_size"]
            clipped = [max(0.0, b[0]), max(0.0, b[1]), min(float(w), b[2]), min(float(h), b[3])]
            out[o["track_id"]] = clipped if not whole or clipped == b else None
    return {k: v for k, v in out.items() if v}


def plan(seq, flags_csv):
    """Trả về {(frame, cam): [issue dict]} cho mọi ảnh cần đưa vào task."""
    labels, calib = load(seq)
    last = max(labels)
    picks = {}
    for row in csv.DictReader(open(flags_csv, encoding="utf-8")):
        f0, f1 = int(row["frame_from"]), int(row["frame_to"])
        msg = f"{row['rule']} {row['value']} | {Path(flags_csv).name} frame {f0}-{f1}"
        if row["cam"]:
            cam = row["cam"]
            for f in sorted({max(f0 - 1, 0), f0, f1}):
                bx = boxes(labels, calib, f, cam).values()
                area = [min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx)]
                tag = "mốc trước cờ" if f < f0 else "trong cờ"
                picks.setdefault((f, cam), []).append({"position": area, "message": f"[{tag}] {msg}"})
        else:
            tid = int(row["track_id"])
            frames = {max(f0 - 1, 0), f0} | ({f1} if row["rule"] == "implied_speed" else set())
            frames = {f for f in frames if f <= last}
            area_of = lambda b: (b[2] - b[0]) * (b[3] - b[1])  # noqa: E731
            cams = [(area_of(b), cam) for cam in calib["intrinsic"] for f in frames
                    if (b := boxes(labels, calib, f, cam, whole=True).get(tid))]
            cams = cams or [(area_of(b), cam) for cam in calib["intrinsic"] for f in frames
                            if (b := boxes(labels, calib, f, cam).get(tid))]
            if not cams:
                continue
            cam = max(cams)[1]
            for f in sorted(frames):
                b = boxes(labels, calib, f, cam).get(tid)
                if b:
                    tag = "mốc trước cờ" if f < f0 else "trong cờ"
                    picks.setdefault((f, cam), []).append(
                        {"position": b, "message": f"[{tag}] track {tid}: {msg}"})
    return dict(sorted(picks.items())), labels, calib


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seq", required=True)
    parser.add_argument("--flags", required=True)
    parser.add_argument("--group", default="LABELKING")
    parser.add_argument("--host", default="http://localhost:8080")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    seq = Path(args.seq)
    picks, labels, calib = plan(seq, args.flags)
    total = len(labels) * len(calib["intrinsic"])
    print(f"{seq.name}: {len(picks)} ảnh cần xem / {total} ảnh của sequence, {sum(map(len, picks.values()))} issue")
    for (f, cam), issues in picks.items():
        print(f"  frame {f:02d} {cam}: " + " || ".join(i["message"] for i in issues))
    if args.dry_run or not picks:
        return

    from cvat_sdk import make_client, models

    name = f"D27-{args.group}-co-{seq.name.replace('sequence_', 'seq')}"
    with tempfile.TemporaryDirectory() as tmp, \
            make_client(args.host, credentials=(os.environ["CVAT_USER"], os.environ["CVAT_PASSWORD"])) as client:
        files = []
        for f, cam in picks:
            dst = Path(tmp) / f"f{f:02d}_{cam}.jpg"
            shutil.copy(seq / f"cameras/{cam}/{f:06d}.jpg", dst)
            files.append(str(dst))
        spec = {"name": name, "labels": [{"name": "chieu_3D", "color": "#33ddff", "type": "rectangle",
                                          "attributes": [{"name": "track_id", "mutable": False, "input_type": "text",
                                                          "default_value": "", "values": [""]}]}]}
        task = client.tasks.create_from_data(spec=spec, resources=files, data_params={"sorting_method": "natural"})
        label = task.get_labels()[0]
        spec_id = label.attributes[0].id
        order = {Path(fr.name).stem: i for i, fr in enumerate(task.get_meta().frames)}
        shapes = []
        for f, cam in picks:
            idx = order[f"f{f:02d}_{cam}"]
            for tid, b in boxes(labels, calib, f, cam).items():
                shapes.append(models.LabeledShapeRequest(
                    type="rectangle", frame=idx, label_id=label.id, points=b,
                    attributes=[models.AttributeValRequest(spec_id=spec_id, value=str(tid))]))
        task.update_annotations(models.PatchedLabeledDataRequest(shapes=shapes))
        job = task.get_jobs()[0]
        for (f, cam), issues in picks.items():
            for issue in issues:
                client.api_client.issues_api.create(models.IssueWriteRequest(
                    job=job.id, frame=order[f"f{f:02d}_{cam}"], position=issue["position"], message=issue["message"]))
        print(f"{name}: task {task.id}, job {job.id} -> {args.host}/tasks/{task.id}/jobs/{job.id}")


if __name__ == "__main__":
    main()
