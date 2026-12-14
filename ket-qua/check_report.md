# Bảng đúng/sai của bộ kiểm tra · Day 27 · LabelKing

Cờ sinh bằng `ket-qua/tinh-nang/luat_nhanh_b.py` (6 luật gốc + 2 luật nhánh B) với `ket-qua/thresholds.yaml`. Chạy `scripts/fusion_checks_l2.py` trên cùng tệp ngưỡng cho đúng 8 cờ đó (2 luật B không báo gì trên seq 01–04). Lượt mở ảnh: 16/30, ghi trong `audit_log.csv`.

| Luật | Sequence | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| calib_step | 01 | 1 | 1 | 1 | 0 | 1/1 | cam03 frame 8–19, 1.10° |
| calib_step | 02, 03, 04 | 0 | – | – | – | – | không cờ; residual tối đa 0.25°/frame |
| moving_only | 03 | 1 | 1 | 1 | 0 | 1/1 | cam05 frame 0–9; lỗi thật kéo dài tới frame 19 (xem dưới) |
| moving_only | 01, 02, 04 | 0 | – | – | – | – | không cờ; hiệu chạy − đỗ tối đa 4.48 px |
| size_plausible | 04 | 1 | 1 | 1 | 0 | 1/1 | track 5, l = 9.50 m, frame 0–19 |
| size_drift (kích thước) | 01 | 1 | 1 | 1 | 0 | 1/1 | track 3, +25 % từ frame 10 |
| size_drift (yaw_flip) | 03 | 1 | 1 | 1 | 0 | 1/1 | track 2, lật 180° frame 6–9 |
| implied_speed | 03 | 2 | 2 | 2 | 0 | 2/2 | track 4 và 6 đổi ID tại frame 11→12, 84 m/s |
| no_support | 04 | 1 | 1 | 1 | 0 | 1/1 | track 90, 0 điểm frame 4–11 |
| ground_contact (B) | 01–04 | 0 | – | – | – | – | đáy cuboid nằm trong −1.88…−1.73 m |
| points_drop (B) | 01–04 | 0 | – | – | – | – | mọi box thật ≥ 336 điểm |
| **Tổng** | 01–04 | **8** | **8** | **8** | **0** | **8/8** | mỗi luật có < 3 cờ nên xem hết |

Ngoài 8 lượt cho cờ, 8 lượt còn lại dùng làm đối chứng: mốc trước lỗi (seq01 f7 cam03, seq03 f5 cam01, seq03 f11 cam01, seq01 f9 cam01), camera khác cùng frame (seq01 f8 cam01), đoạn sau cờ (seq03 f15 cam05) và 3 lượt trên sequence không cờ (seq02 ×2, seq04 f16). Không lượt đối chứng nào thấy lỗi mới.

## Sequence sạch và ngưỡng đã chỉnh vì nó

Seq 02 không có cờ nào, kể cả với ngưỡng mặc định. Hai lượt mở ảnh ở chỗ số liệu "xấu nhất" của seq 02 (cam05 frame 1, hiệu chạy − đỗ 4.4 px; cam03 frame 8, xe gần 9.3 px) đều khớp. Seq 02 vì vậy là thước đo cờ sai:

- `moving_px` hạ 6.0 → 5.0: max hiệu chạy − đỗ trên mọi ô sạch là 4.48 px (seq 02 cam03 frame 1). Đặt 5.0 thì seq 02 vẫn 0 cờ, mà biên cho hold-out rộng hơn. Đặt 4.0 thì seq 02 sẽ có cờ sai, nên dừng ở 5.0.
- `moving_speed_ms` nâng 1.0 → 2.0: xe đỗ của seq 02 rung tới 0.57 m/s, seq 04 tới 0.75 m/s. 1.0 quá sát đuôi đó.
- `no_support_frames` hạ 3 → 2, `yaw_jump_deg` 120 → 90, `v_max_car_ms` 50 → 40: seq 02 vẫn 0 cờ; sàn điểm LiDAR (336), yaw (0°) và vận tốc (14.1 m/s) của dữ liệu sạch còn rất xa ngưỡng.
- Hỏi lại "ngưỡng có quá lỏng không?": seq 02 sạch nên không tự trả lời được, nhóm gieo lỗi đã biết lên bản sao seq 02 (`ket-qua/tinh-nang/phep_thu_nguoc.py`, kết quả `thu_nguoc.csv`, 75 ca). Bắt được: calib ≥ 0.5° (12/12 ca), Δt ≥ 0.05 s (12/12), size ≥ +12 % (12/12), yaw lật (4/4), ID swap (2/2), box ma ≥ 2 frame (3/3), đáy nâng 0.4 m (4/4), box dời 3 m (4/4). Bỏ sót: calib 0.2–0.4° (0/9, đúng ý vì dưới tiêu chí lô 0.5°), size +5 % và +8 % (0/8), đáy nâng 0.2 m (0/4), box ma 1 frame (0/1). 73/75 ca không sinh cờ nào ngoài chỗ gieo. 2 ca còn lại (nâng đáy 0.4 m cho xe chạy track 7 và 9) sinh thêm 1 cờ `moving_only` giả trên cam05 frame 16–18: một xe chạy bị nhãn lệch cũng đẩy trung vị "xe chạy" lên. Bài học: trước khi gán đồng bộ, phải thấy nhiều track xe chạy cùng lệch, không phải một track (seq 03 cam05 đạt điều này: track 7, 8, 9 đều lệch 5.0–33.0 px).

## Phân biệt đồng bộ và calibration

Trung vị độ lệch (px), xe đỗ = speed ≤ 2 m/s. Số trong ngoặc là số quan sát (track × frame).

| Seq | Camera | Đoạn | Xe đỗ | Xe chạy | Chạy − đỗ | Đọc |
| --- | --- | --- | ---: | ---: | ---: | --- |
| 01 | cam03 | frame 0–7 | 1.4 (32) | 2.9 (32) | +1.5 | sạch |
| 01 | cam03 | frame 8–19 | **18.7** (48) | **20.5** (37) | +1.8 | **calibration**: cả hai nhóm cùng lệch |
| 01 | cam01 | frame 8–19 | 2.7 (72) | 2.0 (37) | −0.7 | sạch, đối chứng |
| 01 | cam05 | frame 8–19 | 2.8 (60) | 1.8 (28) | −1.0 | sạch, đối chứng |
| 03 | cam05 | frame 0–9 | 1.9 (50) | **12.5** (35) | +10.6 | **đồng bộ** |
| 03 | cam05 | frame 10–19 | 2.1 (50) | **5.0** (26) | +2.9 | đồng bộ, xe đã ra xa nên px nhỏ |
| 03 | cam01 | frame 0–19 | 2.2 (120) | 1.7 (69) | −0.5 | sạch |
| 03 | cam03 | frame 0–19 | 2.1 (80) | 2.2 (69) | +0.1 | sạch |

Câu chốt: xe đỗ track 2 lệch 15.8 px, xe chạy track 8 lệch 18.3 px trên cam03 frame 8 (seq 01) → calibration. Xe đỗ track 6 lệch 1.7 px, xe chạy track 8 lệch 15.6 px trên cam05 frame 2 (seq 03) → đồng bộ.

Bảng đầy đủ cho cả 15 camera × sequence (seq 01–05): `ket-qua/tinh-nang/nhanh_c.csv`.

## Nhánh C

**CUSUM** trên residual trung vị theo frame của từng camera (μ = trung vị, σ = 1.4826 × MAD trên mọi ô của sequence; k = 1.0σ, h = 8). Trên 10 camera×sequence không lỗi, tổng S cao nhất là 4.7 (seq04 cam05), nên h = 8 còn biên 1.7 lần.

| Seq | Camera | Frame CUSUM bắt đầu | Frame báo | Ghi chú |
| --- | --- | ---: | ---: | --- |
| 01 | cam03 | 8 | 8 | trùng frame calib log đổi (cam_to_velo cam03 đổi ở frame 8) |
| 03 | cam05 | 0 | 4 | lỗi có từ frame đầu; báo trễ 4 frame vì trung vị cả frame trộn xe đỗ |
| còn lại | – | – | – | không báo |

**Hồi quy residual = a × tốc độ track + b** (trên các quan sát từ frame CUSUM bắt đầu):

| Seq | Camera | a (px per m/s) | b (px) | n | Đọc |
| --- | --- | ---: | ---: | ---: | --- |
| 01 | cam03 | −0.10 | **20.7** | 85 | dốc phẳng, chặn cao → calibration, 20.7 px ≈ 1.2° |
| 03 | cam05 | **1.98** | 1.3 | 161 | dốc lớn, chặn ≈ nền → đồng bộ |
| 10 cặp sạch | – | −0.12…0.11 | 2.1…4.1 | 85–196 | không quy luật |

**Ước lượng độ trễ** (quét Δt từ −0.5 đến 0.5 s, dời cuboid xe chạy một đoạn v·Δt rồi chiếu lại): seq03 cam05 cho Δt = **0.21 s**, residual xe chạy giảm từ 9.6 px xuống 2.7 px, ngang mức xe đỗ (2.1 px). Lệch 2 frame ở 10 Hz.

**Recall** = 7/7 họ lỗi nhóm xác nhận bằng mắt trên seq 01–04 (calib cam03, đồng bộ cam05, size drift, yaw lật, ID swap, size phi lý, box ma). Mẫu số là số lỗi chính nhóm tìm được, nên đây là ước lượng lạc quan: lỗi mà cả luật lẫn mắt cùng bỏ sót thì không nằm trong mẫu số. Recall theo khoảng frame thấp hơn: cờ đồng bộ phủ frame 0–9 trên 20 frame lỗi (10/20).

Recall trên lỗi tự gieo (biết đáp án) nằm ở `ket-qua/cvat_features.md`, mục phép thử ngược.

## Sequence 05 (hold-out)

Chạy một lần sau tag `lock-d27` bằng đúng luật và ngưỡng tại tag, ra `ket-qua/flags_holdout.csv`. Tệp cờ giữ nguyên như lúc chạy, cột `checked`/`correct` để trống. Kết quả mở ảnh ghi ở bảng dưới và trong `audit_log.csv` (5 lượt seq05, tổng 21/30).

| Luật | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| calib_step | 1 | 1 | 1 | 0 | 1/1 | cam01 frame 12–19, 0.75°; mở f11 và f12 |
| implied_speed | 2 | 2 | 2 | 0 | 2/2 | track 3 (94.6 m/s) và 8 (90.9 m/s) tráo ID ở 14→15; mở f14, f15 cam05 |
| moving_only, size_plausible, size_drift, no_support, ground_contact, points_drop | 0 | – | – | – | – | không cờ |
| **Tổng** | **3** | **3** | **3** | **0** | **3/3** | |

Calibration hay đồng bộ trên seq 05 (trung vị px, số trong ngoặc là số quan sát):

| Camera | Đoạn | Xe đỗ | Xe chạy | Dốc a (px per m/s) | Chặn b (px) | Đọc |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| cam01 | từ frame 12 (CUSUM bắt đầu và báo ở frame 12) | **13.4** (48) | **12.4** (24) | −0.27 | 14.8 | **calibration**: xe đỗ lệch như xe chạy; calib log cam01 đổi ở frame 12 |
| cam03 | frame 0–19 | 2.3 (85) | 2.6 (64) | 0.04 | 2.5 | sạch |
| cam05 | frame 0–19 | 2.2 (100) | 2.1 (63) | −0.04 | 2.8 | sạch |

Câu chốt: xe đỗ track 2 trên cam01 lệch 2.5 px ở frame 11 rồi 19.3 px ở frame 12; xe chạy track 7 và 9 cùng frame lệch 10.9 và 11.4 px; cam03 và cam05 cùng frame vẫn 1.4–2.7 px.

Kiểm thêm một chỗ không có cờ: track 1 lệch tới 14.4 px ở frame 1–11 trên cam01. Mở f1 cam01 thì đó là xe gần bị cắt mép ảnh, box vẫn ôm xe, không phải lỗi.

Recall trên seq 05 = 2/2 họ lỗi nhóm xác nhận bằng mắt (calibration cam01, ID swap 3 ↔ 8). Giống seq 01–04, mẫu số chỉ gồm lỗi nhóm tự tìm được. Theo phép thử ngược, luật không thấy calib dưới 0.5°, size drift 5–8 % và box ma dài 1 frame, nên chưa loại được khả năng seq 05 còn lỗi nhỏ hơn các mức đó.
