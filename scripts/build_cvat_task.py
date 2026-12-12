"""Package one sequence as a CVAT 3D task zip (point cloud + calibrated camera images).

Accepts two input layouts:
  * VinFast export:       calib.json, lidar/<ms>.bin (float32 x y z i), cameras/<cam>/<ms>.jpg
  * public ONCE:          <id>/<id>.json, lidar_roof/<ms>.bin, <cam>/<ms>.jpg (images already undistorted)
  * the synthetic kit:    calib_log.json, lidar/NNNNNN.pcd, cameras/<cam>/NNNNNN.jpg

Output (CVAT 3D "option 2"): <frame>/<frame>.pcd, <frame>/<cam>.jpg, <frame>/<cam>.jpg.json
The .json sidecar is the cvat-image-meta format read by CVAT >= v2.84.0. Points stay in the LiDAR
sensor frame, so the extrinsic is simply inv(cam_to_velo). Lens distortion is NOT modelled by CVAT:
on wide-angle cameras the projection drifts towards the image edges.

VinFast data is under NDA: read it from its folder, never commit or share the zip.

Usage:
  python build_cvat_task.py --seq data/sequence_01 --out ../d27-cvat/seq01.zip
"""
import argparse
import json
import zipfile
from pathlib import Path

import numpy as np

from day27_geometry import rotate_camera, velo_to_cam, write_pcd_xyz


def sidecar(intrinsic, cam_to_velo):
    return {"format": "cvat-image-meta", "version": 1,
            "camera": {"intrinsic_matrix": np.round(np.asarray(intrinsic, float), 6).tolist()},
            "extrinsic_matrix": np.round(velo_to_cam(cam_to_velo), 8).tolist()}


def load_sequence(seq_dir, cams):
    """Return (frames, calib) where frames = [(stem, lidar_path)] and calib[cam] = {K, mounts(frame idx)}."""
    once_json = seq_dir / f"{seq_dir.name}.json"   # public ONCE: data/<id>/<id>.json
    calib_file = seq_dir / "calib.json" if (seq_dir / "calib.json").exists() else once_json
    if calib_file.exists():  # VinFast export or public ONCE
        raw = json.loads(calib_file.read_text(encoding="utf-8"))["calib"]
        lidar_dir = seq_dir / "lidar" if (seq_dir / "lidar").is_dir() else seq_dir / "lidar_roof"
        frames = [(p.stem, p) for p in sorted(lidar_dir.glob("*.bin"))]
        calib = {c: {"K": raw[c]["cam_intrinsic"], "mount": lambda i, m=raw[c]["cam_to_velo"]: m} for c in raw}
    else:  # synthetic kit
        raw = json.loads((seq_dir / "calib_log.json").read_text(encoding="utf-8"))
        frames = [(p.stem, p) for p in sorted((seq_dir / "lidar").glob("*.pcd"))]
        calib = {c: {"K": raw["intrinsic"][c], "mount": lambda i, m=m: m[i]}
                 for c, m in raw["cam_to_velo_by_frame"].items()}
    if cams:
        missing = [c for c in cams if c not in calib]
        if missing:
            raise SystemExit(f"cameras not in calibration: {missing}; available: {sorted(calib)}")
        calib = {c: calib[c] for c in cams}
    return frames, calib


def pcd_bytes(lidar_path, tmp):
    if lidar_path.suffix == ".pcd":
        return lidar_path.read_bytes()
    pts = np.fromfile(lidar_path, dtype="<f4")
    write_pcd_xyz(tmp, pts[: pts.size // 4 * 4].reshape(-1, 4)[:, :3])
    return tmp.read_bytes()


def build(seq_dir, out_zip, cams=None, max_frames=None, perturb=None):
    seq_dir = Path(seq_dir).expanduser()
    frames, calib = load_sequence(seq_dir, cams)
    frames = frames[:max_frames] if max_frames else frames
    fault = None
    if perturb:
        cam, deg, start = perturb.split(":")
        fault = {"kind": "calib", "cam": cam, "deg": float(deg), "frame_from": int(start)}
    out_path = Path(out_zip).expanduser()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(".tmp.pcd")
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for idx, (stem, lidar) in enumerate(frames):
            archive.writestr(f"{stem}/{stem}.pcd", pcd_bytes(lidar, tmp))
            for cam, info in calib.items():
                image = seq_dir / f"cameras/{cam}/{stem}.jpg"
                if not image.exists():  # public ONCE keeps cameras at the top level
                    image = seq_dir / f"{cam}/{stem}.jpg"
                if not image.exists():
                    continue
                mount = np.asarray(info["mount"](idx), float)
                if fault and cam == fault["cam"] and idx >= fault["frame_from"]:
                    mount = rotate_camera(mount, fault["deg"])
                archive.write(image, f"{stem}/{cam}.jpg")
                archive.writestr(f"{stem}/{cam}.jpg.json", json.dumps(sidecar(info["K"], mount)))
    tmp.unlink(missing_ok=True)
    print(f"{out_zip}: {len(frames)} frames x {len(calib)} cameras")
    return fault


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seq", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--cams", nargs="*", help="cameras to include (default: all)")
    parser.add_argument("--frames", type=int, help="keep only the first N frames")
    parser.add_argument("--perturb", help="coach only: cam:deg:from_frame calibration step")
    parser.add_argument("--key", help="coach only: write the planted fault here")
    args = parser.parse_args()
    fault = build(args.seq, args.out, args.cams, args.frames, args.perturb)
    if fault and args.key:
        key_path = Path(args.key).expanduser()
        key_path.parent.mkdir(parents=True, exist_ok=True)
        key_path.write_text(json.dumps({"sequence": Path(args.seq).name, "faults": [fault]}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
