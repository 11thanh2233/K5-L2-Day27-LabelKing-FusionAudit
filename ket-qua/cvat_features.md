# Xưởng tính năng CVAT · Nhóm LabelKing

Chỉ ghi số tổng hợp. Không có ảnh, ảnh chụp màn hình hay nhãn gốc trong repo. Mã nằm ở `ket-qua/tinh-nang/`.

## Nhật ký chỗ đau khi dùng CVAT

| # | Đang làm gì | Tốn bao nhiêu (click / giây / frame phải lướt) | Mong CVAT làm gì | Bản trả phí có chưa? |
| --- | --- | --- | --- | --- |
| 1 | Bật chiếu cuboid lên ảnh camera | Máy chạy CVAT 2.74.1, phải nâng lên 2.85.0 (dừng 19 container, sao lưu 3 volume khoảng 500 MB, pull lại image) mới có tính năng | Có cảnh báo ngay khi tạo task 3D có ảnh kèm calibration trên bản chưa hỗ trợ | không |
| 2 | Tìm frame bị cờ trong task 3D | Mỗi sequence 20 frame × 3 camera = 60 ảnh; 8 cờ của seq 01–04 nằm rải trong 240 ảnh | Nhảy thẳng tới frame + camera của cờ kế tiếp | không rõ |
| 3 | Đánh giá lệch 9–20 px bằng mắt | CVAT vẽ hình chiếu nhưng không in số px; seq01 cam03 lệch 19 px phải đo bằng script | Hiện residual (px) cạnh mỗi cuboid chiếu | không |
| 4 | Ghi chú lỗi cho người gán nhãn | Job point cloud (workspace Standard 3D) không có tab Issues ở v2.85.0; issue tạo qua API vẫn lưu nhưng không hiện | Issue trong job 3D, gắn vào cuboid và camera | có (Immediate Job Feedback, không rõ có cho 3D) |
| 5 | Kiểm ID swap / vận tốc | CVAT không tính vận tốc track; 84.5 m/s của seq03 track 4/6 chỉ thấy khi xuất nhãn ra chạy `implied_speed` | Cột vận tốc suy ra trong danh sách object, tô đỏ khi vượt ngưỡng | không |

## Thẻ 1 · Cờ lên CVAT (task chỉ chứa ảnh nghi ngờ + issue tại chỗ)

| Mục | Nội dung |
| --- | --- |
| Nguồn | chỗ đau số 2 và 4 |
| Lỗi thật hoặc chỗ đau hôm nay | seq 01 · cam03 · frame 8–19 · lệch 1.10° (18.7 px); seq 03 · track 4/6 · frame 11→12 · 84.5 m/s. Người xem phải tự tìm 8 cờ trong 240 ảnh |
| Họ lỗi | mọi họ: calibration, đồng bộ, size drift, yaw lật, ID swap, ghost |
| Người gán nhãn đang khổ ở đâu | Có tệp cờ nhưng mở CVAT vẫn phải lướt từng frame, đổi từng camera, và không có chỗ ghi lại "chỗ này sai vì sao" |
| Hành vi mong muốn trong CVAT | Khi nhóm QC nạp `flags_0N.csv`, CVAT dựng một job chỉ gồm ảnh (frame, camera) có cờ và frame mốc ngay trước nó, vẽ sẵn hình chiếu cuboid, và mở sẵn issue tại vùng bị cờ ghi luật + số liệu |
| CVAT hiện có | Từ v2.84.0 chiếu cuboid lên ảnh ngữ cảnh trong job 3D; issue có ở job 2D |
| Còn thiếu | Lọc frame theo danh sách ngoài, issue trong job 3D; đề nghị liên quan cvat#11396, cvat#6417 |
| Tier | ⭐⭐⭐ (ghép ⭐⭐ "Task chỉ chứa frame nghi ngờ" và ⭐⭐⭐ "Gắn cờ ngay trong CVAT") |

## Thẻ 2 · Bác sĩ xe đỗ / xe chạy kèm ước lượng độ trễ

| Mục | Nội dung |
| --- | --- |
| Nguồn | lỗi nhãn / cảm biến hôm nay + chỗ đau số 3 |
| Lỗi thật hoặc chỗ đau hôm nay | seq 03 · cam05 · frame 0–19 · xe đỗ 2.1 px, xe chạy 9.6 px; seq 01 · cam03 · xe đỗ 18.7 px, xe chạy 20.5 px |
| Họ lỗi | calibration / đồng bộ |
| Người gán nhãn đang khổ ở đâu | Nhìn một cuboid lệch thì không biết lỗi do calib, đồng bộ hay nhãn; muốn tách phải so nhiều xe trên nhiều frame |
| Hành vi mong muốn trong CVAT | Khi mở một camera, CVAT tách object theo tốc độ track, in trung vị lệch của hai nhóm và chẩn đoán gợi ý; nếu nghi đồng bộ thì ước lượng Δt |
| CVAT hiện có | Chỉ vẽ hình chiếu |
| Còn thiếu | Mọi phép đo; đã làm bằng script `nhanh_c.py`: seq03 cam05 cho Δt = 0.21 s, dốc 1.98 px/(m/s) |
| Tier | ⭐⭐⭐ |

## Thẻ 3 · Phép thử ngược cho bộ luật

| Mục | Nội dung |
| --- | --- |
| Nguồn | seq 02 không có cờ: không biết ngưỡng đang vừa hay quá lỏng |
| Lỗi thật hoặc chỗ đau hôm nay | seq 02 · 3 camera · 0 cờ; trước khi gieo lỗi nhóm không trả lời được "luật bỏ sót gì" |
| Họ lỗi | calibration / đồng bộ / size drift / yaw lật / ID swap / ghost / vật lý |
| Người gán nhãn đang khổ ở đâu | Bản Community không có Honeypots hay QA tự động, nên không có lỗi biết trước để đo người duyệt và luật |
| Hành vi mong muốn trong CVAT | Khi tạo task kiểm, CVAT cho gieo lỗi đã biết (xoay calib, lệch thời gian, đổi ID) vào một bản sao và báo tỉ lệ bắt theo độ lớn lỗi |
| CVAT hiện có | Honeypots ở bản trả phí, chỉ cho nhãn, không cho calibration hay thời gian |
| Còn thiếu | Gieo lỗi cảm biến; đã làm bằng `phep_thu_nguoc.py` (75 ca) |
| Tier | ⭐⭐⭐ |

---

## Tính năng đã làm thật: thẻ số 1 (kèm thẻ 3 làm số đo)

**Chạy lại (≤ 5 dòng, từ gốc repo, CVAT ≥ 2.84 tại localhost:8080):**

```bash
export CVAT_USER=<tai-khoan> CVAT_PASSWORD=<mat-khau>      # PowerShell: $env:CVAT_USER=...; $env:CVAT_PASSWORD=...
for s in 01 03 04; do python ket-qua/tinh-nang/co_len_cvat.py --seq data/sequence_$s --flags ket-qua/flags_$s.csv; done
python ket-qua/tinh-nang/co_len_cvat.py --seq data/sequence_02 --flags ket-qua/flags_02.csv --dry-run
python ket-qua/tinh-nang/phep_thu_nguoc.py --seq data/sequence_02 --thresholds ket-qua/thresholds.yaml --out ket-qua/tinh-nang/thu_nguoc.csv
```

**Đầu ra:** mỗi sequence có cờ thành một task 2D `D27-LABELKING-co-seq0N`. Mở job, tab Issues liệt kê cờ theo frame; mỗi ảnh có rectangle `chieu_3D` (thuộc tính `track_id`) là hình chiếu cuboid tính bằng cùng công thức CVAT dùng cho task 3D. Lần chạy của nhóm tạo task 88 (seq01), 89 (seq03), 90 (seq04), 91 (seq05, chạy sau tag), tổng 17 issue cho seq 01–04 và 126 rectangle. `--dry-run` chỉ in danh sách ảnh, không cần CVAT.

**Số đo trước / sau:**

| Sequence | Trước (cách cũ của nhóm) | Sau (có tính năng) | Ghi chú |
| --- | --- | --- | --- |
| 01 | 60 ảnh để lướt; nhóm chọn tay 5 lượt mở | 5 ảnh, 5 issue | 2 cờ; tool tự chọn đúng 4 ảnh nhóm đã mở tay (f7/f8 cam03, f9/f10 cam01) + f19 cam03 |
| 02 | 60 ảnh; nhóm mở 2 lượt đối chứng | 0 ảnh | không cờ, task không được tạo |
| 03 | 60 ảnh; nhóm chọn tay 6 lượt | 7 ảnh, 10 issue | 4 cờ; ID swap được đặt trên cam03 nơi cả hai box nằm trọn trong ảnh |
| 04 | 60 ảnh; nhóm chọn tay 3 lượt | 2 ảnh, 2 issue | 2 cờ |
| **01–04** | **240 ảnh** | **14 ảnh (5.8 %)** | 8/8 cờ có ít nhất 1 ảnh trong cờ và issue tại chỗ |

Số đo cho luật (thẻ 3), 75 ca gieo trên bản sao seq 02: bắt calib ≥ 0.5° 12/12, Δt ≥ 0.05 s 12/12, size ≥ +12 % 12/12, yaw lật 4/4, ID swap 2/2, box ma ≥ 2 frame 3/3; bỏ sót calib 0.2–0.4° 0/9, size +5–8 % 0/8, đáy nâng 0.2 m 0/4, box ma 1 frame 0/1. Trước khi có phép thử, recall của nhóm chỉ có mẫu số là lỗi tự tìm bằng mắt (7/7).

**Giới hạn đã biết:**

- Ảnh trong task 2D là ảnh gốc; rectangle là hộp bao của 8 góc cuboid chiếu, nên xe gần mép ảnh có box bị cắt và trông lệch hơn thực tế (seq05 track 1 lệch 10–14 px vì lý do này).
- Cờ theo camera chỉ lấy 3 ảnh (mốc, đầu, cuối); lỗi đồng bộ seq03 cam05 kéo dài tới frame 19 nhưng cờ dừng ở frame 9, nên task không có ảnh frame 10–19.
- Mỗi lần chạy tạo task mới, chưa có bước xóa task cũ cùng tên.
- Phép thử ngược chỉ gieo trên seq 02; lỗi đồng bộ được mô phỏng bằng cách dời detection 2D, không render lại ảnh.

**Nhóm kiểm gợi ý bằng cách:** so danh sách ảnh `--dry-run` với 16 lượt nhóm đã mở tay (4/5 ảnh seq01 trùng); đếm issue và rectangle trả về từ `GET /api/issues` và `/api/tasks/{id}/annotations` (17 issue, 126 rectangle cho seq 01–04); với phép thử ngược, đọc lại một ca bị nghi (nâng đáy 0.4 m sinh thêm cờ `moving_only`) bằng cách chạy riêng ca đó và in toàn bộ cờ.

**Tốn lượt mở ảnh?** Không. Dựng task và issue không mở ảnh; 16 lượt xác nhận cờ seq 01–04 đã ghi trong `audit_log.csv` từ trước.

## Demo 2 phút

| Giây | Nội dung |
| --- | --- |
| 0–20 | seq 01 cam03 lệch 18.7 px từ frame 8; seq 03 track 4/6 đổi ID ở 84.5 m/s |
| 20–80 | Chạy `co_len_cvat.py --dry-run` cho seq 03, rồi mở task 89 trên CVAT, tab Issues |
| 80–105 | 240 ảnh → 14 ảnh; luật bắt calib ≥ 0.5° 12/12, bỏ sót 0.2–0.4° |
| 105–120 | Thiếu: issue trong job 3D, residual px cạnh cuboid, lọc frame theo tệp cờ |
