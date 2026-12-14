# Báo cáo cá nhân — Võ Duy Thành · 2A202603211

## 1. Thông tin thành viên

- Họ tên: Võ Duy Thành
- MSSV: 2A202603211
- Email: 11thanh2233@gmail.com
- Bí danh & vai trò trong nhóm: P2, người chạy lệnh. Giữ repo, chạy `labkit` và bộ luật, viết luật nhánh B, nâng CVAT và làm công cụ cho phần Xưởng CVAT.

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: `no_support_frames` 3 → 2. Đếm điểm LiDAR trong 800 box của 40 track thật: ít nhất 336 điểm. Track 90 (seq 04) có 0 điểm ở cả 8 frame. Khoảng cách xa thế thì yêu cầu 3 frame liền là thừa, hạ còn 2 để bắt box ma ngắn. Sau này phép thử ngược xác nhận: box ma 2 frame bị bắt, 1 frame thì không.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq 01, frame 8, track 2 (xe đỗ), cam03, cờ `calib_step` 1.10°. Đúng. Frame 7 box ôm xe (0.8 px). Frame 8 cả cụm box trên cam03 dời sang trái: xe đỗ track 2 lệch 15.8 px, xe chạy track 8 lệch 18.3 px, cùng hướng. Xem lại `calib_log.json`: `cam_to_velo` của cam03 đổi đúng ở frame 8, hai camera kia không đổi. Vậy là calib log sai từ frame 8, không dính tới nhãn.
- Một lần đổi ý khi thấy số liệu mới: định viết luật `points_drop` với tỉ lệ 0.5 so với trung vị của track. Chạy thử thì xe chạy seq 02 track 7 có lúc chỉ 348 điểm so với trung vị 524 (tỉ lệ 0.66) chỉ vì xe đi xa. 0.5 vẫn qua nhưng sát quá, nên chốt 0.3 và đòi 2 frame liền.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: dòng thay đổi trong calib log. Khi `cam_to_velo` của một camera đổi ở frame k và residual nhảy đúng frame k, gần như chắc là calibration. Đồng bộ thì calib log không đổi gì, chỉ xe chạy lệch.

## 3. Bằng chứng

- `ket-qua/flags_01..04.csv`, `ket-qua/flags_holdout.csv` (chạy một lần sau `lock-d27`).
- `ket-qua/tinh-nang/luat_nhanh_b.py`: luật `ground_contact` và `points_drop`, đọc từ khóa `rules_b` để script gốc vẫn dùng được cùng tệp ngưỡng.
- `ket-qua/tinh-nang/nhanh_c.py` + `nhanh_c.csv`: CUSUM, hồi quy, quét Δt. Kết quả seq03 cam05: Δt = 0.21 s.
- `ket-qua/tinh-nang/co_len_cvat.py`, `ket-qua/cvat_features.md`: task 2D 88–91 trên CVAT local, 17 issue cho seq 01–04.
- Nâng CVAT local 2.74.1 → 2.85.0 bằng `scripts/upgrade_cvat.sh` (có sao lưu db/data/keys), tạo task 3D 84–87 bằng `push_cvat_labels.py`.
- `ket-qua/audit_log.csv`: các lượt P2.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lệch thời gian giữa ảnh và LiDAR. Mã SNS, hoặc PRC nếu lỗi ở khâu gán timestamp. Muốn chắc thì quét Δt: dời cuboid xe chạy theo v·Δt rồi chiếu lại, residual giảm về mức xe đỗ là đúng đồng bộ (seq03 cam05 giảm từ 9.6 xuống 2.7 px ở Δt = 0.21 s).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Không khóa thì không có cách nào chứng minh ngưỡng không được chỉnh sau khi đã nhìn seq 05. Tag `lock-d27` trỏ vào một commit cố định, ai cũng kiểm được.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: ID swap hoặc một frame bị đặt box nhầm chỗ. Mở frame sau bước nhảy ở camera thấy rõ xe: box ôm xe nhưng mang ID của xe bên cạnh là swap, box nằm trên đường trống là đặt nhầm.
