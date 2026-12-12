"""Tạo task 3D trên CVAT local từ zip của build_cvat_task.py và đẩy cuboid từ labels.json.

Dùng `cvat-sdk>=2.84,<3` để đưa cuboid (dạng Track kèm thuộc tính `track_id`) vào task CVAT
để bật chiếu cuboid 3D lên ảnh cam01, cam03, cam05.

Ví dụ:
  # Tạo task D27-N01-seq01 từ zip đã đóng gói và đẩy cuboid từ data/sequence_01/labels.json
  python scripts/push_cvat_labels.py create --seq data/sequence_01 --zip ../d27-cvat/seq01.zip --group N01 --host http://localhost:8080 --user <tai-khoan>

  # Hoặc đẩy cuboid vào một task 3D trống đã tạo sẵn trên CVAT
  python scripts/push_cvat_labels.py push --labels data/sequence_01/labels.json --task 12 --host http://localhost:8080 --user <tai-khoan>
"""
import argparse
import getpass
import json
import os
from pathlib import Path

LABEL_SPEC = [
    {
        "name": "Car",
        "color": "#3399ff",
        "type": "any",
        "attributes": [
            {
                "name": "track_id",
                "mutable": False,
                "input_type": "text",
                "default_value": "",
                "values": [""],
            }
        ],
    }
]


def load_tracks(labels_path):
    """Đọc labels.json và nhóm các cuboid theo track_id."""
    doc = json.loads(Path(labels_path).read_text(encoding="utf-8-sig"))
    frames = doc.get("frames", [])
    by_track = {}
    max_frame = 0
    for fr in frames:
        fidx = int(fr["frame"])
        max_frame = max(max_frame, fidx)
        for obj in fr.get("objects", []):
            tid = str(obj["track_id"])
            by_track.setdefault(tid, []).append((fidx, obj))
    return by_track, max_frame


def build_tracks_payload(labels_path, frame_map, label_id, track_id_spec_id=None):
    """Dựng danh sách dict mô tả Track 3D chuẩn CVAT từ labels.json.

    `frame_map` ánh xạ số frame gốc (int) -> chỉ số frame trong CVAT task (int).
    Mỗi cuboid có đúng 16 số: [x, y, z, 0, 0, yaw, l, w, h] + [0.0]*7.
    """
    by_track, max_src_frame = load_tracks(labels_path)
    max_task_frame = max(frame_map.values(), default=max_src_frame)
    tracks = []
    for tid, items in sorted(by_track.items(), key=lambda kv: (len(kv[0]), kv[0])):
        mapped = sorted(
            ((frame_map[fidx], obj) for fidx, obj in items if fidx in frame_map),
            key=lambda x: x[0],
        )
        if not mapped:
            continue
        frame_dict = {f: obj for f, obj in mapped}
        shapes = []
        for f in sorted(frame_dict):
            b = frame_dict[f]
            pts = [float(b["x"]), float(b["y"]), float(b["z"]), 0.0, 0.0, float(b["yaw"]),
                   float(b["l"]), float(b["w"]), float(b["h"])] + [0.0] * 7
            shapes.append({"type": "cuboid", "frame": f, "points": pts, "outside": False, "occluded": False})
            if f + 1 not in frame_dict and f < max_task_frame:
                shapes.append({"type": "cuboid", "frame": f + 1, "points": pts, "outside": True, "occluded": False})
        attrs = [{"spec_id": track_id_spec_id, "value": tid}] if track_id_spec_id is not None else []
        tracks.append({
            "frame": shapes[0]["frame"],
            "label_id": label_id,
            "shapes": shapes,
            "attributes": attrs,
        })
    return tracks


def _client(args):
    from cvat_sdk import make_client

    secret = os.environ.get("CVAT_PASSWORD") or getpass.getpass("Mật khẩu CVAT: ")
    return make_client(args.host, credentials=(args.user, secret))


def _frame_map_from_task(task):
    meta = task.get_meta()
    fmap = {}
    for idx, frame in enumerate(meta.frames):
        stem = Path(frame.name).stem.removesuffix("_pcd")
        try:
            fmap[int(stem)] = idx
        except ValueError:
            fmap[idx] = idx
    return fmap


def push_into_task(task, labels_path, *, task_name=None):
    from cvat_sdk import models

    ann = task.get_annotations()
    if ann.shapes or ann.tracks or ann.tags:
        if task_name is not None:
            print(f"{task_name}: task {task.id} đã có annotation, giữ nguyên.")
            return
        raise SystemExit("Task đã có cuboid. Chỉ đẩy vào task trống để tránh ghi đè.")
    labels = {label.name: label for label in task.get_labels()}
    if "Car" not in labels:
        raise SystemExit("Task thiếu nhãn 'Car'. Tạo task bằng lệnh create hoặc thêm nhãn 'Car' trước.")
    car_label = labels["Car"]
    spec_ids = {a.name: a.id for a in (getattr(car_label, "attributes", None) or ())}
    fmap = _frame_map_from_task(task)
    payload = build_tracks_payload(labels_path, fmap, car_label.id, spec_ids.get("track_id"))
    tracks_req = [
        models.LabeledTrackRequest(
            frame=tr["frame"],
            label_id=tr["label_id"],
            attributes=[models.AttributeValRequest(**a) for a in tr["attributes"]],
            shapes=[models.TrackedShapeRequest(**s) for s in tr["shapes"]],
        )
        for tr in payload
    ]
    if tracks_req:
        task.update_annotations(models.PatchedLabeledDataRequest(tracks=tracks_req))
    print(f"Task {task.id}: đã đẩy {len(tracks_req)} Track từ {labels_path}")


def cmd_create(args):
    seq_dir = Path(args.seq).expanduser()
    labels_path = seq_dir / "labels.json"
    zip_path = Path(args.zip).expanduser()
    if not labels_path.is_file():
        raise SystemExit(f"Thiếu {labels_path}")
    if not zip_path.is_file():
        raise SystemExit(f"Thiếu {zip_path}. Chạy build_cvat_task.py trước.")
    group = args.group.strip().upper()
    if not group or not group.replace("-", "").isalnum():
        raise SystemExit("--group chỉ gồm chữ, số và dấu gạch ngang, ví dụ N01")
    suffix = seq_dir.name.replace("sequence_", "seq")
    name = args.name or f"D27-{group}-{suffix}"
    with _client(args) as client:
        matches = [t for t in client.tasks.list() if t.name == name]
        if len(matches) > 1:
            ids = ", ".join(str(t.id) for t in matches)
            raise SystemExit(f"{name}: có nhiều task cùng tên (ID {ids}). Đổi tên task dư rồi chạy lại.")
        if matches:
            task = client.tasks.retrieve(matches[0].id)
            print(f"{name}: dùng lại task {task.id}.")
            if not getattr(task, "size", 0):
                task.upload_data([str(zip_path)])
                task.fetch()
        else:
            task = client.tasks.create_from_data(spec={"name": name, "labels": LABEL_SPEC}, resources=[str(zip_path)])
            print(f"{name}: đã tạo task {task.id}.")
        push_into_task(task, labels_path, task_name=name)


def cmd_push(args):
    labels_path = Path(args.labels).expanduser()
    if not labels_path.is_file():
        raise SystemExit(f"Thiếu {labels_path}")
    with _client(args) as client:
        push_into_task(client.tasks.retrieve(args.task), labels_path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_create = sub.add_parser("create", help="tạo (hoặc dùng lại) task 3D từ zip và đẩy cuboid từ labels.json")
    p_create.add_argument("--seq", required=True, help="thư mục sequence, ví dụ data/sequence_01")
    p_create.add_argument("--zip", required=True, help="tệp zip do build_cvat_task.py tạo")
    p_create.add_argument("--group", required=True, help="mã nhóm, ví dụ N01")
    p_create.add_argument("--name", help="tên task tùy chọn (mặc định D27-<NHOM>-seq0N)")
    p_create.add_argument("--host", default="http://localhost:8080")
    p_create.add_argument("--user", required=True)
    p_create.set_defaults(func=cmd_create)

    p_push = sub.add_parser("push", help="đẩy cuboid từ labels.json vào task 3D trống đã tạo sẵn")
    p_push.add_argument("--labels", required=True, help="đường dẫn tới labels.json")
    p_push.add_argument("--task", type=int, required=True, help="ID task trên CVAT")
    p_push.add_argument("--host", default="http://localhost:8080")
    p_push.add_argument("--user", required=True)
    p_push.set_defaults(func=cmd_push)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
