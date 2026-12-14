# Báo cáo nhóm · Day 27

## 1. Thông tin nhóm

- Tên nhóm: LabelKing (K5 · L2)
- Nhánh thực hiện: C, có làm luôn phần B (2 luật mới, bảng xe đỗ / xe chạy theo camera)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md). Tóm tắt: P1 Bùi Anh Dũng (guideline, ngưỡng), P2 Võ Duy Thành (chạy lệnh, luật B, công cụ CVAT), P3 Lê Vĩnh Khải (nhật ký, quỹ lượt), P4 Nguyễn Minh Hiếu (QC, quyết định, phép thử ngược), P5 Trần Quang Nam (trưởng nhóm, điều phối, slide).

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- Bảng ngưỡng đã khóa tại tag `lock-d27`: xem `ket-qua/thresholds.yaml`. Đổi 5 trên 7 ngưỡng so với mặc định, đều theo đuôi phân bố của 41 track trên seq 01–04: `moving_px` 6.0 → 5.0 (hiệu chạy − đỗ sạch tối đa 4.48 px), `moving_speed_ms` 1.0 → 2.0 (xe đỗ rung tới 0.75 m/s), `yaw_jump_deg` 120 → 90, `v_max_car_ms` 50 → 40, `no_support_frames` 3 → 2. `calib_deg` giữ 0.5.
- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem `ket-qua/check_report.md`. Seq 01–04 cho 8 cờ, mở ảnh xác nhận cả 8, precision 8/8. Hai luật nhánh B (`ground_contact`, `points_drop`) không báo gì trên dữ liệu thật; trên lỗi tự gieo thì bắt được đáy nâng 0.4 m (4/4) và box dời 3 m (4/4).
- Quỹ lượt mở ảnh đã dùng: `21 / 30` lượt (seq01 5, seq02 2, seq03 6, seq04 3, seq05 5; không track nào quá 2 lượt). Chi tiết trong `ket-qua/audit_log.csv`.

Bảy họ lỗi tìm thấy trên seq 01–04:

| Seq | Lỗi | Con số |
| --- | --- | --- |
| 01 | calibration cam03 từ frame 8 | xe đỗ 18.7 px, xe chạy 20.5 px; trước frame 8 là 1.4 / 2.9 px |
| 01 | size drift track 3 từ frame 10 | l 4.35 → 5.44 m |
| 03 | đồng bộ cam05 cả sequence | xe đỗ 2.1 px, xe chạy 9.6 px, Δt ước lượng 0.21 s |
| 03 | yaw lật track 2 frame 6–9 | nhảy 180° |
| 03 | ID swap track 4 ↔ 6 từ frame 12 | 84.5 m/s |
| 04 | size phi lý track 5 | l = 9.50 m |
| 04 | box ma track 90 frame 4–11 | 0 điểm LiDAR |

Seq 02 sạch. Nhóm dùng nó để kiểm cờ sai: mọi ngưỡng mới đều cho 0 cờ trên seq 02.

## 3. Kết quả sequence kiểm tra (sequence 05)

Tóm tắt cờ phát hiện trong `ket-qua/flags_holdout.csv` sau tag `lock-d27`:

Chạy đúng một lần, ngưỡng và luật giữ nguyên như tại tag. Ra 3 cờ:

- `calib_step` cam01 frame 12–19, 0.75°. Mở frame 11 và 12: xe đỗ track 2 từ 2.5 px lên 19.3 px, xe chạy track 7 và 9 lên 10.9 và 11.4 px, cam03 và cam05 cùng frame vẫn 1.4–2.7 px. Calib log cam01 đổi đúng ở frame 12. Kết luận calibration, SNS.
- `implied_speed` track 3 (94.6 m/s) và track 8 (90.9 m/s) ở frame 14→15. Mở frame 14 và 15 trên cam05: nhãn của xe đỗ và xe chạy tráo nhau. ID swap, LBL.

Cả 3 cờ đúng (3/3). Nhóm có dùng 1 lượt kiểm một chỗ số liệu lạ không có cờ (track 1 lệch tới 14.4 px ở nửa đầu); ảnh cho thấy đó là xe gần bị cắt mép, không phải lỗi. Thứ nhóm không thể khẳng định: seq 05 có lỗi nhỏ hơn ngưỡng hay không. Phép thử ngược cho thấy luật không thấy calib 0.2–0.4°, size drift 5–8 % và box ma dài 1 frame.

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong `ket-qua/qc6.csv` và `ket-qua/decision.md`):

- Hold, SNS: seq01 cam03 frame 8–19; seq05 cam01 frame 12–19 (mở lại khi hiệu chuẩn xong và residual ≤ 9 px); seq03 cam05 frame 0–19 (mở lại khi dời mốc thời gian ảnh khoảng −0.21 s và hiệu chạy − đỗ < 5 px).
- Rework, LBL: seq01 track 3 frame 10–19; seq03 track 2 frame 6–9 và ID 4 ↔ 6 frame 12–19; seq04 track 5 (cả track) và xóa track 90; seq05 ID 3 ↔ 8 frame 15–19.
- Release: seq 02 toàn bộ; mọi camera và track còn lại của seq 01, 03, 04, 05.

Không Hold cả sequence nào. Lý do: với mỗi lỗi cảm biến, hai camera kia cùng frame đều sạch (1.4–2.8 px), còn lỗi nhãn nằm gọn trong một hoặc hai track.

## 5. Tổng hợp đóng góp và phần nâng cao (nếu có)

- Chi tiết đóng góp cá nhân và Exit ticket nằm trong từng tệp `report/team/<MSSV>_<HoTen>.md`.
- Nếu có làm phần cộng điểm Xưởng tính năng CVAT: xem `ket-qua/cvat_features.md` và mã trong `ket-qua/tinh-nang/`.

Phần nâng cao nhóm đã làm:

- Nhánh C (`nhanh_c.py`): CUSUM báo seq01 cam03 ở frame 8 và seq03 cam05 ở frame 4 (lỗi có từ frame 0), không báo ở 10 camera×sequence sạch (S cao nhất 4.7, ngưỡng h = 8). Hồi quy tách rõ hai kiểu: calibration dốc ≈ 0, chặn 14.8–20.7 px; đồng bộ dốc 1.98 px/(m/s), chặn 1.3 px.
- Xưởng CVAT: nâng CVAT local từ 2.74.1 lên 2.85.0 để có chiếu cuboid, tạo task 3D cho seq 01–04 (task 84–87). Công cụ `co_len_cvat.py` dựng task 2D chỉ gồm ảnh có cờ, vẽ sẵn hình chiếu và tạo issue: 240 ảnh còn 14, 17 issue. `phep_thu_nguoc.py` gieo 75 lỗi biết trước lên bản sao seq 02 để đo recall theo độ lớn lỗi.

Một chuyện nhóm làm chưa tốt, ghi lại để lần sau sửa: cờ đồng bộ seq03 chỉ phủ frame 0–9 trong khi lỗi kéo dài tới frame 19. Luật lấy trung vị theo frame, khi xe chạy ra xa thì px nhỏ lại và tụt dưới 5 px. Nhóm chỉ phát hiện ra nhờ một lượt mở ảnh ở frame 15. Nếu làm lại, luật đồng bộ nên đo theo tỉ lệ px trên tốc độ ảnh của từng track thay vì px tuyệt đối.
