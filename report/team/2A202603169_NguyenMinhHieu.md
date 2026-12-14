# Báo cáo cá nhân — Nguyễn Minh Hiếu · 2A202603169

## 1. Thông tin thành viên

- Họ tên: Nguyễn Minh Hiếu
- MSSV: 2A202603169
- Email: harutoryuoma@gmail.com
- Bí danh & vai trò trong nhóm: P4, Trưởng QC. Điền `qc6.csv`, viết `decision.md`, và làm phép thử ngược để biết luật bỏ sót gì.

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: `v_max_car_ms` 40. Vận tốc suy ra lớn nhất của các track sạch là 14.1 m/s (seq01 track 10). Hai track bị tráo ID ở seq 03 nhảy 84.5 m/s. Tôi đặt 40 m/s, gần gấp 3 lần đuôi sạch và dưới một nửa giá trị lỗi. Seq 05 sau đó có ID swap ở 90.9 và 94.6 m/s, vẫn nằm xa ngưỡng.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq 03, frame 11 và 12, track 4 (và 6 trên cùng ảnh), cam01, cờ `implied_speed`. Đúng. Ở frame 11, nhãn 4 nằm trên xe gần (x = 23.0 m), nhãn 6 trên xe xa (x = 31.5 m). Frame 12 đảo lại. Hai box vẫn ôm đúng xe, chỉ có ID tráo, và chiều dài cũng tráo theo (4.42 ↔ 4.48 m). LBL, Rework từ frame 12 tới hết.
- Một lần đổi ý khi thấy số liệu mới: tôi từng muốn ghi seq 03 cam05 là Hold "frame 0–9" theo đúng khoảng cờ. Lượt mở ảnh ở frame 15 và bảng nửa sau (xe chạy 5.0 px, xe đỗ 2.1 px) làm tôi đổi thành frame 0–19. Quyết định theo đơn vị nhỏ nhất có bằng chứng, nhưng khoảng cờ của luật không phải lúc nào cũng là khoảng của lỗi.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: hệ số hồi quy residual theo tốc độ. Seq03 cam05 dốc 1.98 px cho mỗi m/s, chặn 1.3 px: đồng bộ. Seq01 cam03 dốc −0.10, chặn 20.7 px: calibration. Con số này khó cãi hơn một ảnh.

Tôi cũng làm `phep_thu_nguoc.py` vì nghi ngờ con số 8/8. Precision cao chưa nói luật bắt được bao nhiêu. Gieo 75 lỗi biết trước vào bản sao seq 02: luật bắt calib từ 0.5° (12/12) nhưng bỏ hết 0.2–0.4° (0/9), bỏ size drift 5–8 % (0/8), bỏ box ma dài 1 frame. Có 2 ca sinh cờ sai: nâng đáy một xe chạy 0.4 m làm luật `moving_only` báo đồng bộ ở cam05. Vì vậy trong `decision.md` tôi viết rõ "Release" chỉ có nghĩa là không thấy lỗi lớn hơn các mức này.

## 3. Bằng chứng

- `ket-qua/qc6.csv`: 15 dòng camera × sequence, mọi Hold/Rework có `condition`.
- `ket-qua/decision.md`: 14 dòng quyết định, mỗi dòng một con số.
- `ket-qua/tinh-nang/phep_thu_nguoc.py`, `ket-qua/tinh-nang/thu_nguoc.csv`.
- `ket-qua/audit_log.csv`: các lượt P4 (seq01 f9–f10 size drift, seq03 f11–f12 ID swap, seq05 f14–f15 ID swap).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Đồng bộ thời gian của camera đó, SNS hoặc PRC. Nhưng phải xem có phải chỉ một xe chạy lệch không: phép thử ngược của nhóm cho thấy một xe chạy bị nhãn sai (đáy nâng 0.4 m) cũng tạo đúng chữ ký này. Nhiều xe chạy cùng lệch, và lệch tăng theo tốc độ, mới là đồng bộ.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Hold-out đo khả năng của luật trên dữ liệu chưa thấy. Chỉnh ngưỡng sau khi nhìn seq 05 là làm luật khớp với chính bài thi, số đo mất ý nghĩa.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Tráo ID giữa hai xe, hoặc nhãn một frame đặt sai vị trí. Trước khi mở ảnh, xem kích thước: nếu l, w, h của track cũng đổi đúng frame đó và khớp với track kia thì nghiêng về tráo ID. Lượt mở ảnh đặt ở frame sau bước nhảy, trên camera thấy trọn cả hai xe.
