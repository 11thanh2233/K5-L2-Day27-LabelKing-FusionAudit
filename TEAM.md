# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): LabelKing (LABELKING)
- Lớp / Level: K5 · L2
- Nhánh thực hiện: C (gồm cả phần B: 2 luật mới và bảng xe đỗ / xe chạy theo camera)
- Repo nhóm: `K5-L2-Day27-LabelKing-FusionAudit`

## Thành viên

Dùng cột `Bí danh` (`P1` … `P5`) khi ghi cột `reviewer` trong `ket-qua/audit_log.csv`.

| STT | Họ tên | MSSV | Email | Bí danh | Vai trò |
| --: | ------ | ---- | ----- | ------- | ------- |
|   1 | Bùi Anh Dũng | 2A202603033 | buianhdung157@gmail.com | P1 | Trưởng guideline (chốt ngưỡng `thresholds.yaml`, ghi lý do từ phân bố) |
|   2 | Võ Duy Thành | 2A202603211 | 11thanh2233@gmail.com | P2 | Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, luật nhánh B, giữ tên tệp) |
|   3 | Lê Vĩnh Khải | 2A202603322 | levinhkhai17092005@gmail.com | P3 | Trưởng nhật ký (`audit_log.csv`, giữ quỹ 30 lượt) |
|   4 | Nguyễn Minh Hiếu | 2A202603169 | harutoryuoma@gmail.com | P4 | Trưởng QC (`qc6.csv`, `decision.md`, kiểm mỗi nhận định có một con số) |
|   5 | Trần Quang Nam | 2A202603118 | tranquangnam244@gmail.com | P5 | Trưởng nhóm, Điều phối (giữ giờ, 5 slide, báo cáo nhóm) |

Phân máy: seq 01 + 02 trên máy P2, seq 03 trên máy P4, seq 04 trên máy P5. Chỉ P3 ghi `audit_log.csv`.

## Ghi nhận T1 · Ba nhân chứng (frame 0, sequence 01)

- Xe đỗ track: 2 (speed 0.57 m/s, rung nhãn): hình chiếu lệch 0.9 px trên cam01, 1.1 px trên cam03; cuboid ôm xe cam, điểm LiDAR trong box 372.
- Xe chạy track: 7 (13.05 m/s): lệch 0.8 px trên cam01, 3.0 px trên cam03, 2.3 px trên cam05.
- Nhân chứng đang bất đồng (nếu có): ở frame 0 cả ba đồng ý trên cả 3 camera (residual tối đa 3.4 px, cam05 track 6). Bất đồng chỉ xuất hiện về sau: từ frame 8 ảnh cam03 lệch khỏi cặp nhãn–điểm khoảng 19 px, còn cặp nhãn–điểm vẫn khớp, nên nghi cặp ảnh–điểm (calibration), chưa nghi nhãn.

## Cá nhân

Báo cáo riêng của từng người nằm trong `report/team/<MSSV>_<HoTen>.md`.
