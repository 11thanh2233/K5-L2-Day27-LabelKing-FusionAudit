# Báo cáo cá nhân — Trần Quang Nam · 2A202603118

## 1. Thông tin thành viên

- Họ tên: Trần Quang Nam
- MSSV: 2A202603118
- Email: tranquangnam244@gmail.com
- Bí danh & vai trò trong nhóm: P5, trưởng nhóm kiêm Điều phối. Chia vai, giữ mốc phút 80 và 135, làm 6 trang `present.pdf`, viết báo cáo nhóm.

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: `yaw_jump_deg` 90. Trong 41 track, 40 track có bước nhảy hướng lớn nhất 0.0°, chỉ seq 03 track 2 là 180°. Ngưỡng 120 mặc định vẫn bắt được, nhưng tôi muốn bắt cả kiểu lật nửa vời (90–120°) nếu seq 05 có. Xe thật ở 10 Hz không quay quá vài độ mỗi frame, nên 90 không gây cờ sai.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq 04, frame 0, track 5, cam01, cờ `size_plausible` (l = 9.50 m). Đúng. Cuboid dài gần gấp đôi thân xe và chồng sang chỗ track 3. Tôi đã nghi đây là hai xe bị gộp làm một, nhưng số điểm LiDAR trong box là 374, ngang một xe bình thường. Vậy chỉ có một xe, người gán kéo box quá dài. Lỗi người gán, LBL.
- Một lần đổi ý khi thấy số liệu mới: theo lịch tôi muốn dừng mở ảnh ở khoảng 16 lượt để giữ quỹ cho seq 05. Khi seq 05 có cờ, tôi chốt cho nhóm dùng 5 lượt, trong đó 1 lượt cho track 1 không có cờ nhưng residual tới 14.4 px. Không ra lỗi. Xe gần, bị cắt mép ảnh. Nhưng nhờ lượt đó nhóm trả lời được câu "sao không gắn cờ track 1" bằng bằng chứng thay vì đoán.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: xe đỗ có lệch hay không. Bảng ở slide 3: seq01 cam03 và seq05 cam01 thì xe đỗ lệch 13–19 px, seq03 cam05 thì xe đỗ chỉ 2.1 px.

Về điều phối. Nhóm 5 người mà mọi lệnh chạy trên một máy thì nghẽn ngay. Tôi tách sequence theo máy (seq 01–02 máy Thành, seq 03 máy Hiếu, seq 04 máy tôi) và giữ quy định chỉ Khải được ghi nhật ký. Tag `lock-d27` được đẩy trước khi seq 05 có trong thư mục `data/`, nên thứ tự đúng như yêu cầu.

## 3. Bằng chứng

- `TEAM.md`: bảng vai và mục T1.
- `ket-qua/present.pdf`: 5 slide theo yêu cầu (ngưỡng, cờ đúng/sai, calib hay đồng bộ, seq 05, quyết định) và slide 6 cho phần Xưởng CVAT. Không có ảnh dữ liệu, chỉ bảng và biểu đồ.
- `report/team/group_report.md`.
- `ket-qua/audit_log.csv`: các lượt P5 (seq02 f8 cam03, seq04 f0 cam01, seq04 f16 cam01).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lệch đồng bộ thời gian giữa camera và LiDAR, mã SNS (hoặc PRC). Calibration bị loại vì nó làm xe đỗ lệch y như xe chạy.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để giữ hold-out trung thực. Ngưỡng chọn trên seq 01–04 rồi đem đi thử ở chỗ mới mới cho biết luật tổng quát tới đâu. Ngoài ra tag còn là bằng chứng cho người chấm rằng nhóm không sửa sau.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Có thể hai xe đổi ID, có thể box một frame bị kéo sang chỗ khác. Tôi mở ảnh ở frame ngay sau bước nhảy: box vẫn đúng xe nhưng số ID đổi xe thì là đổi ID; box lơ lửng chỗ không có xe thì là box đặt sai.
