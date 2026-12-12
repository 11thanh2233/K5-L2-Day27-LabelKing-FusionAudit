# Quy định làm bài · Day 27

- Gói dữ liệu đến từ zip của coach. Giải nén vào `data/` (đã bị bỏ qua) hoặc ra ngoài repo. Zip task CVAT ghi ra ngoài repo. Không commit PCD/BIN, ảnh camera, zip hay ảnh chụp CVAT. Hồ sơ nộp ở `ket-qua/`; nháp riêng ở `local/`.
- Nếu coach phát thêm dữ liệu VinFast để xem trong CVAT: dữ liệu theo thỏa thuận bảo mật, chỉ xem trong chương trình, không chụp lại hay chia sẻ ra ngoài. Bài nộp không chứa tệp, ảnh, điểm hay nhãn VinFast; báo cáo chỉ ghi số tổng hợp.
- Fork sẽ công khai khi repo gốc mở public. PDF chỉ dùng bảng, biểu đồ, sơ đồ; cần minh họa thì mở CVAT local khi trình bày.
- Mỗi người chạy CVAT local tại `http://localhost:8080`. Không có server chung, không chia sẻ tài khoản.
- Quỹ 30 lượt mở ảnh cho cả nhóm, gắn với `track_id`; tối đa 3 lượt mỗi track, 10 lượt mỗi sequence. Xem lại ảnh đã mở không tốn thêm. Mỗi lượt một dòng `audit_log.csv`.
- Không có nhãn chuẩn. Không suy ra bản sạch bằng dữ liệu từ nguồn khác; nếu thấy có nguồn như vậy, báo coach. Gói nào có thư mục `coach/` thì dừng lại và báo coach.
- Phút 80: commit `thresholds.yaml`, tag `lock-d27`, push tag. Sequence 05 chạy đúng một lần với ngưỡng đã khóa.
- AI chỉ dùng khi coach cho phép và chỉ trên số liệu, không đưa ảnh. Ghi cách nhóm kiểm lại gợi ý.
- Giữ đúng tên tệp nộp. Dùng bí danh hoặc mã vai trong hồ sơ.
