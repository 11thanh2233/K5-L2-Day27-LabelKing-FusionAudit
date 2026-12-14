# Báo cáo cá nhân — Lê Vĩnh Khải · 2A202603322

## 1. Thông tin thành viên

- Họ tên: Lê Vĩnh Khải
- MSSV: 2A202603322
- Email: levinhkhai17092005@gmail.com
- Bí danh & vai trò trong nhóm: P3, Trưởng nhật ký. Mình là người duy nhất ghi `audit_log.csv` và giữ quỹ 30 lượt.

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: tệp ngưỡng do Dũng giữ, phần của mình là đề xuất giữ `calib_min_frames` = 3. Trên 208 ô camera × frame sạch, residual trung vị cao nhất chỉ 0.25°, chưa ô nào chạm 0.5° dù một frame. Hạ xuống 1 hay 2 cũng chưa sinh cờ sai. Có điều 3 frame (0.3 s) vẫn hợp lý hơn để một frame bị che khuất không biến thành cờ.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq 04, frame 5, track 90, cam01, cờ `no_support`. Đúng. Chỗ cuboid nằm là mặt đường trống giữa xe track 5 và xe track 1, không có xe, không có detection 2D, 0 điểm LiDAR ở cả 8 frame. Box ma.
- Một lần đổi ý khi thấy số liệu mới: lúc đầu mình định dùng 3 lượt cho cờ đồng bộ seq 03 (frame 2, 5, 9 trên cam05) để xem kỹ. Bảng theo frame của Dũng làm kế hoạch đổi: ở frame 10–19 hiệu xe chạy − xe đỗ vẫn còn khoảng 3 px chứ không về 0. Thế là một lượt chuyển sang frame 15, ngoài khoảng cờ. Lượt đó cho thấy xe chạy gần (track 8) vẫn lệch khoảng 25 px, tức lỗi kéo dài cả sequence chứ không dừng ở frame 9 như cờ báo. Một lượt ngoài cờ cho nhiều thông tin hơn một lượt thứ ba trong cờ.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so camera khác cùng frame. Calibration thì chỉ một camera hỏng, các camera kia khớp (seq01 frame 8: cam01 2.7 px trong khi cam03 lệch khoảng 19 px). Đồng bộ cũng thường chỉ ở một camera, nên dấu này tách lỗi cảm biến khỏi lỗi nhãn, còn tách calib khỏi đồng bộ thì vẫn phải nhờ xe đỗ.

## 3. Bằng chứng

- `ket-qua/audit_log.csv`: 21 dòng, mỗi dòng đủ `track_id`, `reason`, `finding`. Phân bổ: seq01 5, seq02 2, seq03 6, seq04 3, seq05 5. Không track nào quá 2 lượt, không sequence nào quá 6.
- Quy ước ghi lượt: một bộ (seq, frame, camera) mới tính một lượt và gắn vào track đang kiểm. Xem lại ảnh cũ để đọc track khác thì không tính (ví dụ track 6 ở seq03 f11–12 đọc trên cùng ảnh của track 4).
- `ket-qua/check_report.md`: bảng precision dạng đúng/đã xem và danh sách 8 lượt đối chứng.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Ảnh của camera đó không cùng thời điểm với LiDAR và nhãn. Mã SNS, cũng chấp nhận PRC. Trong nhật ký phải có số px của cả hai nhóm xe, không chỉ ghi "xe chạy lệch".
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Vì hold-out chỉ có giá trị khi luật được chốt trước. Nếu chỉnh sau khi xem, số bắt được trên seq 05 sẽ đẹp hơn thực tế và mình không biết luật có dùng được cho lô sau không.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Một là hai xe tráo ID, hai là box ở một frame đặt nhầm vị trí. Dùng một lượt ở frame ngay sau bước nhảy: nếu thấy box vẫn ôm xe nhưng con số ID chuyển sang xe khác thì là tráo ID (như seq03 track 4/6 và seq05 track 3/8).
