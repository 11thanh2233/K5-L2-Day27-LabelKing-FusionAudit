# Lab 27 · Kiểm định hợp nhất Camera–LiDAR

Mọi lệnh chạy từ gốc repo, gói thực hành đã giải nén vào `data/`. Hồ sơ ghi vào `ket-qua/`.

## T1 · Ba nhân chứng (0–15′)

```sh
cp templates/team.md ket-qua/team.md
python check_setup.py --data data --cvat-url http://localhost:8080
python scripts/build_cvat_task.py --seq data/sequence_01 --out ../d27-cvat/seq01.zip
```

Tạo task 3D `D27-<NHOM>-seq01` trong CVAT từ zip trên. Bật hiển thị ảnh camera: khung cuboid được chiếu lên cam01, cam03, cam05. Mỗi người trả lời trong `team.md`: ở frame 0, ba nhân chứng (điểm LiDAR, ảnh, cuboid) có đồng ý không? Đây là lượt mở ảnh làm quen, **không** tính vào quỹ.

```sh
python -m labkit --checkpoint team
```

## T2 · Sức khỏe track, chọn ngưỡng (15–40′)

```sh
for s in 01 02 03 04; do python -m labkit --health sequence_$s; done
cp templates/thresholds.yaml ket-qua/thresholds.yaml
```

Mỗi `track_health_0N.csv` có một dòng mỗi track: `speed_ms, l_mean, size_cv, max_yaw_jump_deg, median_residual_px`. Nhìn phân bố trên **cả bốn** sequence trước khi chọn ngưỡng. Ngưỡng tốt tách được đuôi phân bố, không đặt sát giá trị trung vị. Ghi lý do sau `# lý do:` trên cùng dòng, ví dụ `size_cv: 0.05  # lý do: 38/40 track < 0.02, hai track 0.09 và 0.11`.

```sh
python -m labkit --checkpoint thresholds
```

## T3 · Chạy bộ kiểm tra, xác nhận cờ (40–80′)

```sh
for s in 01 02 03 04; do
  python scripts/fusion_checks_l2.py --seq data/sequence_$s --thresholds ket-qua/thresholds.yaml --out ket-qua/flags_$s.csv
done
cp templates/audit_log.csv templates/check_report.md ket-qua/
```

Với mỗi luật, xem ít nhất 3 cờ (hoặc tất cả nếu ít hơn) trong CVAT. Mỗi lượt mở ảnh: Trưởng nhật ký ghi một dòng `audit_log.csv`, rồi Người chạy lệnh điền `checked=yes` và `correct=yes|no` vào dòng cờ tương ứng. Precision trong `check_report.md` viết dạng **đúng/đã xem** (ví dụ `3/4`), không viết phần trăm khi mẫu nhỏ.

Sequence không có cờ nào vẫn phải được nhắc trong `check_report.md`: ngưỡng có đang quá lỏng không?

**Calibration hay đồng bộ thời gian?** Cả hai làm hình chiếu lệch so với ảnh. Tách bằng xe đỗ và xe chạy:

| Dấu hiệu | Calibration (`calib_step`) | Đồng bộ (`moving_only`) |
| --- | --- | --- |
| Xe đỗ | Lệch | Khớp |
| Xe chạy | Lệch như xe đỗ | Lệch, tăng theo tốc độ |
| Theo thời gian | Bước nhảy từ một frame rồi giữ | Chỉ khi có xe chạy trong khung |

Ghi số px trung vị của hai nhóm vào `check_report.md`. 0,5° ≈ 9 px tại tâm ảnh (fx = 1000 px, cả 3 camera).

```sh
python -m labkit --checkpoint flags
git add ket-qua && git commit -m "khoa nguong day 27"
git tag lock-d27 && git push origin HEAD lock-d27
```

## T4 · Sequence kiểm tra (80–95′)

Coach phát `sequence_05` sau khi thấy tag. Chạy **một lần**, không chỉnh ngưỡng:

```sh
python scripts/fusion_checks_l2.py --seq data/sequence_05 --thresholds ket-qua/thresholds.yaml --out ket-qua/flags_holdout.csv
python -m labkit --checkpoint holdout
```

Được dùng phần quỹ lượt còn lại để xác nhận cờ của sequence 05.

## T5 · Nguyên nhân gốc, Phiếu QC 6, quyết định (95–135′)

```sh
cp templates/qc6.csv templates/decision.md ket-qua/
```

Mỗi dòng `qc6.csv` là một camera × sequence. Mã nguyên nhân gốc:

| Mã | Ý nghĩa | Ví dụ |
| --- | --- | --- |
| LBL | Người gán nhãn | Kích thước trôi, yaw lật, nhầm ID |
| MDL | Mô hình tiền gán nhãn | Box ma không có điểm LiDAR |
| SNS | Cảm biến | Calibration xoay, lệch đồng bộ |
| PRC | Quy trình | Guideline thiếu, không có bước kiểm |

Quyết định ở đơn vị nhỏ nhất đúng: "camXX từ frame k" tốt hơn "Hold cả sequence 0N". Mọi Hold/Rework ghi điều kiện để mở lại. Sequence chưa kiểm xong thì `sync_signature=chua_kiem` và **Hold**.

```sh
python -m labkit --checkpoint submit
```

## T6 · Trình bày (135–180′)

5 slide, xuất `ket-qua/present.pdf`: (1) ngưỡng và lý do, (2) một cờ đúng và một cờ sai kèm số, (3) calibration hay đồng bộ, (4) kết quả sequence 05, (5) quyết định và điều kiện. Không dán ảnh chụp dữ liệu.

## Mở rộng

**Nhánh B.** Viết 2 luật mới trong `scripts/fusion_checks_l2.py` theo `rule_template()`, ví dụ số điểm LiDAR trong box giảm đột ngột, hoặc chiều cao box bất thường theo lớp. Thêm bảng độ lệch trung vị xe đỗ / xe chạy theo từng camera vào `check_report.md`.

**Nhánh C.** CUSUM trên chuỗi độ lệch theo frame để ước lượng frame bắt đầu lỗi calibration; hồi quy độ lệch theo tốc độ track để tách đồng bộ (hệ số dốc ≠ 0) khỏi calibration (hệ số chặn ≠ 0); báo recall có mẫu số (ví dụ "bắt 5 trong 6 lỗi nhóm tìm được bằng mắt").

**Điểm cộng · Xưởng tính năng CVAT.** Chọn một tính năng từ thực đơn ⭐/⭐⭐/⭐⭐⭐ hoặc tự nghĩ, làm cho nó chạy và demo 2 phút: xem [nang-cao-cvat.md](nang-cao-cvat.md). Nộp `ket-qua/cvat_features.md` từ [mẫu](../templates/cvat_features.md) và mã trong `ket-qua/tinh-nang/`.
