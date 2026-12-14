# Quyết định bàn giao · Day 27 · LabelKing

Người chốt: P4 (Trưởng QC). Đơn vị nhỏ nhất có bằng chứng: lỗi cảm biến chốt theo camera × đoạn frame, lỗi nhãn chốt theo track × đoạn frame. Trong `qc6.csv`, cột `flags_confirmed` của một camera gồm cờ riêng của camera đó cộng cờ theo track của cả sequence (cờ track không gắn camera nên được đếm ở cả 3 dòng).

| Sequence | Đơn vị (camera/track/đoạn) | Quyết định | Con số làm bằng chứng | Điều kiện |
| --- | --- | --- | --- | --- |
| 01 | cam03 frame 8–19 | Hold · SNS | Xe đỗ 18.7 px (48 qs), xe chạy 20.5 px (37 qs) sau frame 8, trước đó 1.4 / 2.9 px; cam01, cam05 cùng đoạn 2.4–2.8 px. Hồi quy: dốc −0.10 px/(m/s), chặn 20.7 px. Calib log cam03 đổi đúng frame 8, CUSUM báo frame 8 | Hiệu chuẩn lại cam03, chạy lại `calib_step` ra trung vị ≤ 9 px (0.5°) thì Release |
| 01 | cam03 frame 0–7; cam01, cam05 cả sequence | Release | 2.1–2.4 px, không cờ sensor | – |
| 01 | track 3 frame 10–19 | Rework · LBL | l nhảy 4.35 → 5.44 m (+25 %), box trùm ra ngoài xe (lượt seq01 f10) | Sửa l về 4.35 m, chạy lại `size_drift` không cờ |
| 02 | cả sequence, 3 camera | Release | 0 cờ; residual trung vị 1.6–3.1 px; 2 lượt mở ảnh ở chỗ số xấu nhất đều khớp | – |
| 03 | cam05 frame 0–19 | Hold · SNS (chấp nhận PRC) | Xe đỗ 2.1 px (100 qs), xe chạy 9.6 px (61 qs); dốc 1.98 px/(m/s), chặn 1.3 px; Δt ước lượng 0.21 s đưa xe chạy về 2.7 px | Dời mốc thời gian ảnh cam05 ≈ −0.21 s (hoặc thu lại), chạy lại `moving_only` không cờ, chạy − đỗ < 5 px |
| 03 | cam01, cam03 | Release (phần sensor) | Chạy − đỗ −0.5 và +0.1 px | – |
| 03 | track 2 frame 6–9 | Rework · LBL | yaw nhảy 180° ở frame 6 và quay lại ở frame 10; xe đỗ | Đặt lại yaw = −3.14 cho 4 frame |
| 03 | track 4 và 6 frame 12–19 | Rework · LBL | Vận tốc suy ra 84.5 m/s ở 11→12; hai vị trí x 23.0 ↔ 31.5 m tráo nhau; l 4.42 ↔ 4.48 m tráo theo | Trả ID 4 ↔ 6 cho frame 12–19, chạy lại `implied_speed` không cờ |
| 04 | track 5 cả 20 frame | Rework · LBL | l = 9.50 m (khoảng hợp lý 3–6 m), trong box 374 điểm = một xe | Đo lại l theo cụm điểm, chạy lại `size_plausible` |
| 04 | track 90 frame 4–11 | Rework · LBL (chấp nhận MDL) | 0 điểm LiDAR 8/8 frame, không detection 2D, ảnh là mặt đường trống | Xóa track 90 |
| 04 | 3 camera, mọi track khác | Release | 0 cờ sensor; residual 1.8–3.1 px | – |
| 05 | cam01 frame 12–19 | Hold · SNS | Xe đỗ 13.4 px (48 qs), xe chạy 12.4 px (24 qs) từ frame 12; frame 0–11 cùng camera 1.2–3.2 px; dốc −0.27, chặn 14.8 px; `calib_step` 0.75° | Hiệu chuẩn lại cam01, chạy lại ra ≤ 9 px |
| 05 | cam01 frame 0–11; cam03, cam05 | Release | 2.1–2.6 px, không cờ sensor | – |
| 05 | track 3 và 8 frame 15–19 | Rework · LBL | 94.6 / 90.9 m/s ở 14→15; xe đỗ (y −6.1) và xe chạy (y 1.8) tráo nhãn | Trả ID 3 ↔ 8 cho frame 15–19 |

Không có Hold nào dạng "chưa kiểm": cả 5 sequence đều đã chạy luật và mở ảnh (21/30 lượt). Điều chưa kiểm được ghi rõ: luật của nhóm bỏ sót calib dưới 0.5°, size drift dưới 10 % và box ma 1 frame (phép thử ngược), nên "Release" ở đây nghĩa là không thấy lỗi lớn hơn các mức đó.

Mã nguyên nhân: `LBL` (người gán nhãn; box ma chấp nhận cả `MDL`), `MDL` (mô hình tiền gán nhãn / box ma), `SNS` (cảm biến/calib; đồng bộ chấp nhận cả `PRC`), `PRC` (quy trình/xử lý dữ liệu; đồng bộ chấp nhận cả `SNS`).
