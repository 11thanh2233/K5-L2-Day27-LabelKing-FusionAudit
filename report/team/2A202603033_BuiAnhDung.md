# Báo cáo cá nhân — Bùi Anh Dũng · 2A202603033

## 1. Thông tin thành viên

- Họ tên: Bùi Anh Dũng
- MSSV: 2A202603033
- Email: buianhdung157@gmail.com
- Bí danh & vai trò trong nhóm: P1, Trưởng guideline. Tôi giữ `ket-qua/thresholds.yaml` và chịu trách nhiệm phần lý do của từng ngưỡng.

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: `moving_px` 5.0. Tôi lấy hiệu "xe chạy − xe đỗ" theo từng camera × frame trên cả bốn sequence, bỏ ra hai camera đã có lỗi rõ (seq01 cam03 từ frame 8, seq03 cam05), còn lại 208 ô. Trung vị −0.02 px, p99 4.0 px, lớn nhất 4.48 px. Đặt 5.0 là vừa qua ô sạch lớn nhất; đặt 4.0 thì seq 02 sẽ bắt đầu có cờ sai. Ngưỡng mặc định 6.0 cũng không sai trên dữ liệu thực hành, nhưng tôi muốn chừa biên cho hold-out, nơi lỗi đồng bộ có thể nhỏ hơn.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq 03, frame 5 và 6, track 2, cam01, cờ `yaw_flip`. Đúng. Ở frame 5 mặt trước cuboid quay về phía camera, giống các xe đỗ cùng hàng (yaw −3.14). Sang frame 6 yaw thành 0.00, mặt trước quay đi, trong khi thân box vẫn ôm đúng chiếc xe đỗ. Xe đỗ không tự quay 180° trong 0.1 s, nên đây là lỗi người gán, kéo dài tới frame 9.
- Một lần đổi ý khi thấy số liệu mới: lúc đầu tôi định giữ `moving_speed_ms` = 1.0 như mặc định. Khi xếp `speed_ms` của 41 track, xe đỗ của seq 04 lên tới 0.75 m/s chỉ vì nhãn rung. 1.0 sát quá. Khoảng trống thật nằm giữa 0.75 và 6.77 m/s, nên tôi nâng lên 2.0.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: xe đỗ. Đồng bộ không làm xe đỗ lệch, vì xe đứng yên thì trễ bao lâu cũng vậy. Seq03 cam05 xe đỗ chỉ 2.1 px trong khi xe chạy 9.6 px; seq01 cam03 thì xe đỗ đã lệch 18.7 px.

## 3. Bằng chứng

- `ket-qua/thresholds.yaml`: toàn bộ 7 dòng có `# lý do:` và phần khóa nhánh B (`rules_b`, `ground_tol_m`, `points_drop_ratio`, `points_drop_frames`).
- `ket-qua/track_health_01..04.csv`: chạy `labkit --health` cho bốn sequence.
- `ket-qua/audit_log.csv`: 3 lượt mang bí danh P1 (seq01 f8 cam01 đối chứng, seq03 f5 và f6 cam01 cho yaw lật, seq05 f1 cam01 track 1).
- `ket-qua/check_report.md`, mục "Sequence sạch và ngưỡng đã chỉnh vì nó".

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Ở đồng bộ thời gian giữa camera đó và LiDAR: ảnh chụp lệch thời điểm so với nhãn, nên chỉ vật đang chạy bị trượt. Mã SNS (lệch đồng hồ cảm biến) hoặc PRC nếu do bước xử lý gán sai timestamp. Trước khi chốt tôi vẫn kiểm xem có nhiều track xe chạy cùng lệch không, vì một track nhãn sai cũng đẩy được trung vị xe chạy lên.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để số đo trên seq 05 là số của bộ luật, không phải số của việc chỉnh luật theo đáp án. Nếu nhìn seq 05 rồi sửa ngưỡng, seq 05 biến thành dữ liệu dev và hết khả năng cho biết luật làm việc thế nào trên dữ liệu mới.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: (a) ID swap: hai xe đổi nhãn cho nhau nên tâm "nhảy" giữa hai vị trí; (b) nhãn của một frame đặt sai chỗ (box dời đi rồi quay lại). Mở ảnh ở frame ngay sau bước nhảy, trên camera thấy cả hai xe: nếu box vẫn ôm xe nhưng ID nằm trên xe khác thì là swap; nếu box nằm chỗ không có xe thì là box đặt sai.
