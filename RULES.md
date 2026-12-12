# Quy định làm bài · Day 27

- Gói dữ liệu đến từ zip của coach. Giải nén vào `data/` (đã bị bỏ qua) hoặc ra ngoài repo. Zip task CVAT ghi ra ngoài repo (`../d27-cvat/`). Không commit PCD/BIN, ảnh camera, zip hay ảnh chụp CVAT. Hồ sơ kỹ thuật nộp ở `ket-qua/`; báo cáo nhóm và cá nhân ở `report/team/`; nháp riêng ở `local/`.
- Nếu coach phát thêm dữ liệu VinFast để xem trong CVAT: dữ liệu theo thỏa thuận bảo mật, chỉ xem trong chương trình, không chụp lại hay chia sẻ ra ngoài. Bài nộp không chứa tệp, ảnh, điểm hay nhãn VinFast; báo cáo chỉ ghi số tổng hợp.
- Repo bài nộp phải fork từ repo đề ở chế độ **public**. PDF chỉ dùng bảng, biểu đồ, sơ đồ; cần minh họa thì mở CVAT local khi trình bày. Không commit mật khẩu CVAT, API key hay `.env` (khi dùng `push_cvat_labels.py`, nhập mật khẩu lúc script hỏi hoặc qua biến môi trường `CVAT_PASSWORD`).
- Mỗi người chạy CVAT local tại `http://localhost:8080`. Không có server chung, không chia sẻ tài khoản.
- Quỹ 30 lượt mở ảnh cho cả nhóm, gắn với `track_id`; tối đa 3 lượt mỗi track, 10 lượt mỗi sequence. Xem lại ảnh đã mở không tốn thêm. Mỗi lượt một dòng `ket-qua/audit_log.csv` có đủ `track_id`, `reason` và `finding`.
- Không có nhãn chuẩn. Không suy ra bản sạch bằng dữ liệu từ nguồn khác; nếu thấy có nguồn như vậy, báo coach. Gói nào có thư mục `coach/` thì dừng lại và báo coach.
- Phút 80: commit `ket-qua/thresholds.yaml` cùng các tệp T1–T3, gắn tag `lock-d27`, push nhánh và tag. `sequence_05` chạy đúng một lần với ngưỡng đã khóa.
- AI chỉ dùng khi coach cho phép và chỉ trên số liệu/mã nguồn, không đưa ảnh vào. Ghi rõ cách nhóm kiểm lại gợi ý.
- Giữ đúng tên tệp nộp. Khai báo đủ Họ tên và MSSV trong `TEAM.md` và `report/team/<MSSV>_<HoTen>.md`; có thể dùng bí danh (`P1`…`P5`) trong cột `reviewer` của `audit_log.csv`.
