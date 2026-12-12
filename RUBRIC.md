# Cách chấm · Day 27

| Tiêu chí | Điểm | Bằng chứng |
| --- | ---: | --- |
| Ngưỡng có lý do từ dữ liệu | 15 | `ket-qua/thresholds.yaml` đủ 6 ngưỡng, mỗi ngưỡng một lý do dựa trên phân bố trong `track_health_0N.csv` (9); `calib_deg` giữ 0,5 (2); điều chỉnh khi gặp sequence sạch được ghi lại trong `ket-qua/check_report.md` (4) |
| Xác nhận cờ và nhật ký | 20 | Mỗi luật ≥ 3 cờ được xem, hoặc tất cả nếu ít hơn (8); precision ghi dạng "đúng/đã xem" (4); ≤ 30 lượt, ≤ 3 lượt/track, ≤ 10 lượt/sequence (4); mọi lượt có đủ lý do (`reason`) và phát hiện (`finding`) (4) |
| Nhận diện họ lỗi và mã nguyên nhân | 20 | Đúng họ lỗi, đúng camera/track, đúng khoảng frame (12); phân biệt đồng bộ và calibration bằng so sánh xe đỗ / xe chạy có số px (8). Mã gốc chấp nhận: calib → `SNS`; đồng bộ → `SNS` hoặc `PRC`; box ma (ghost) → `LBL` hoặc `MDL`; các lỗi cuboid/ID khác → `LBL` |
| Kết quả sequence kiểm tra | 15 | Coach chấm `ket-qua/flags_holdout.csv` theo đúng camera/track và khoảng frame: bắt được lỗi (9), ít cờ sai (4), chạy đúng một lần sau tag `lock-d27` (2) |
| Phiếu QC 6 và quyết định | 15 | `ket-qua/qc6.csv` nhất quán với bằng chứng (6); quyết định đúng đơn vị nhỏ nhất (camera từ frame F, một track, hay cả sequence) (5); mọi Hold/Rework có điều kiện rõ ràng (4) |
| Trình bày và chất vấn | 10 | 5 slide (`ket-qua/present.pdf`), mỗi kết luận một con số (6); trả lời có căn cứ, "chưa kiểm" khi đúng sự thật (4) |
| Exit ticket | 5 | 3 câu cá nhân trong `report/team/<MSSV>_<HoTen>.md` (hoặc phiếu của coach nếu lớp dùng form riêng) |

Tổng 100 điểm, chấm theo nhóm (phần Exit ticket và hồ sơ cá nhân yêu cầu đủ `TEAM.md` + `report/team/<MSSV>_<HoTen>.md` cho từng thành viên). Cùng tiêu chí cho cả ba nhánh; mỗi hạng mục chấm theo mức đang tiến tới / đạt / vượt. "Vượt" cần bằng chứng sâu hơn mức tối thiểu: nhánh B có bảng độ lệch trung vị xe đỗ / xe chạy theo camera, nhánh C có CUSUM và hệ số hồi quy đúng camera. Nhánh A làm trọn đạt khoảng 85–90.

**Điểm cộng (tối đa +10, tùy chọn): Xưởng tính năng CVAT.** Hướng dẫn: [ngay-27/nang-cao-cvat.md](ngay-27/nang-cao-cvat.md); mẫu: [templates/cvat_features.md](templates/cvat_features.md). Đề xuất có căn cứ: ≥ 3 thẻ tính năng, mỗi thẻ gắn với một lỗi thật (seq/track/camera + số liệu) hoặc chỗ đau đo được khi dùng CVAT, hành vi mong muốn và chỗ CVAT còn thiếu (+3). Làm thật: một thẻ chạy trên seq 01–04 bằng ≤ 5 dòng lệnh, coach chạy lại được (+3). Số đo trước/sau có mẫu số, so với cách cũ của nhóm (+2). Sáng tạo và trình diễn: ngoài thực đơn hoặc ghép ≥ 2 ý tưởng, demo ≤ 2 phút, tự nêu giới hạn (+2). Không làm không bị trừ.

Coach chỉ công bố điểm tổng hợp, không công bố vị trí lỗi gieo.
