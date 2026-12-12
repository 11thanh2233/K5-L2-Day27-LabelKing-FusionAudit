"""Shared geometry for the Day 27 kit.

Conventions (match CVAT >= v2.84 camera-projection.ts):
- LiDAR frame: x forward, y left, z up (metres).
- Camera frame: OpenCV (x right, y down, z forward).
- CVAT cuboid points: [x, y, z, rx, ry, rz, size_x, size_y, size_z]; corners are rotated
  with Euler order XYZ, then the 3x4 LiDAR->camera extrinsic is applied, then K.
- calib_log.json stores cam_to_velo (camera->LiDAR, 4x4) like the lab data; CVAT needs
  the inverse (LiDAR->camera, top 3 rows).
"""
import numpy as np


def euler_xyz(rx, ry, rz):
    """Rotation matrix equal to THREE.Euler(rx, ry, rz, 'XYZ')."""
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    rot_x = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    rot_y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rot_z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rot_x @ rot_y @ rot_z


def cuboid_corners(box):
    """8 corners (8x3, LiDAR frame) of a box dict with x,y,z,l,w,h,yaw (z = centre)."""
    signs = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], float)
    half = np.array([box["l"], box["w"], box["h"]]) / 2
    rot = euler_xyz(0.0, 0.0, box["yaw"])
    return (signs * half) @ rot.T + np.array([box["x"], box["y"], box["z"]])


def velo_to_cam(cam_to_velo):
    """Invert a 4x4 camera->LiDAR transform into the 3x4 LiDAR->camera extrinsic."""
    return np.linalg.inv(np.asarray(cam_to_velo, float))[:3]


def project_points(points, intrinsic, extrinsic, near=0.1):
    """Project Nx3 LiDAR points. Returns (Nx2 pixels, mask of points in front)."""
    cam = np.c_[points, np.ones(len(points))] @ np.asarray(extrinsic).T
    front = cam[:, 2] > near
    pix = cam @ np.asarray(intrinsic).T
    with np.errstate(divide="ignore", invalid="ignore"):
        pix = pix[:, :2] / pix[:, 2:3]
    return pix, front


def project_box(box, intrinsic, extrinsic, size):
    """2D bounding box [x0,y0,x1,y1] of a cuboid, or None if any corner is behind or it is off-image."""
    pix, front = project_points(cuboid_corners(box), intrinsic, extrinsic)
    if not front.all():
        return None
    x0, y0 = pix.min(0)
    x1, y1 = pix.max(0)
    width, height = size
    if x1 < 0 or y1 < 0 or x0 > width or y0 > height:
        return None
    return [float(x0), float(y0), float(x1), float(y1)]


def camera_mount(yaw_deg, translation=(0.2, 0.0, -0.1)):
    """Nominal camera->LiDAR 4x4 for a camera looking along LiDAR yaw `yaw_deg`."""
    yaw = np.radians(yaw_deg)
    forward = np.array([np.cos(yaw), np.sin(yaw), 0.0])
    right = np.array([np.sin(yaw), -np.cos(yaw), 0.0])
    down = np.array([0.0, 0.0, -1.0])
    mat = np.eye(4)
    mat[:3, :3] = np.c_[right, down, forward]
    mat[:3, 3] = translation
    return mat


def rotate_camera(cam_to_velo, yaw_deg):
    """Perturb a camera->LiDAR mount by a rotation about the camera's own vertical (y) axis."""
    angle = np.radians(yaw_deg)
    rot = np.eye(4)
    rot[:3, :3] = [[np.cos(angle), 0, np.sin(angle)], [0, 1, 0], [-np.sin(angle), 0, np.cos(angle)]]
    return np.asarray(cam_to_velo) @ rot


def read_pcd_xyz(path):
    """Read x y z from a binary PCD written by this kit (or any float32 xyz-first binary PCD)."""
    raw = open(path, "rb").read()
    head_end = raw.index(b"DATA binary\n") + len(b"DATA binary\n")
    header = raw[:head_end].decode().split("\n")
    fields = next(line for line in header if line.startswith("FIELDS")).split()[1:]
    count = int(next(line for line in header if line.startswith("POINTS")).split()[1])
    data = np.frombuffer(raw[head_end:], dtype=np.float32, count=count * len(fields))
    return data.reshape(count, len(fields))[:, :3].astype(float)


def write_pcd_xyz(path, points):
    points = np.asarray(points, np.float32)
    header = (
        "VERSION 0.7\nFIELDS x y z\nSIZE 4 4 4\nTYPE F F F\nCOUNT 1 1 1\n"
        f"WIDTH {len(points)}\nHEIGHT 1\nVIEWPOINT 0 0 0 1 0 0 0\nPOINTS {len(points)}\nDATA binary\n"
    )
    with open(path, "wb") as handle:
        handle.write(header.encode() + points.tobytes())


def points_in_box(points, box, margin=0.1):
    """Count LiDAR points inside a cuboid (with a small margin)."""
    rot = euler_xyz(0.0, 0.0, box["yaw"])
    local = (points - [box["x"], box["y"], box["z"]]) @ rot
    half = np.array([box["l"], box["w"], box["h"]]) / 2 + margin
    return int((np.abs(local) <= half).all(1).sum())
