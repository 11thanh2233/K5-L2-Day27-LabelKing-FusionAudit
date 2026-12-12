# Chặng và điểm tự kiểm · Day 27

Hai mốc cứng: phút 80 (tag `lock-d27`) và phút 135 (khóa bài). Sequence nào chưa kiểm đến mốc cuối thì ghi `sync_signature=chua_kiem`, chọn **Hold** và nêu điều kiện kiểm thêm (có thể để trống `main_root_cause` hoặc ghi `chua_kiem`).

| Khi nào | Bằng chứng cần có | Tự kiểm |
| --- | --- | --- |
| Phút 15 · T1 | `TEAM.md` ở gốc có đủ MSSV và vai; đã nạp task CVAT `seq01` kèm cuboid; nhóm nói được nhân chứng nào bất đồng | `python check_setup.py --data data --cvat-url http://localhost:8080` và `python -m labkit --checkpoint team` |
| Phút 40 · T2 | `ket-qua/track_health_01..04.csv`, `ket-qua/thresholds.yaml` mỗi ngưỡng một `# lý do:` | `python -m labkit --checkpoint thresholds` |
| Phút 80 · T3 | `ket-qua/flags_01..04.csv` có cột checked/correct, `ket-qua/audit_log.csv` ≤ 30 dòng (đủ reason & finding), `ket-qua/check_report.md` | `python -m labkit --checkpoint flags`, rồi `git tag lock-d27` và `git push origin HEAD` / `git push origin lock-d27` |
| Phút 95 · T4 | `ket-qua/flags_holdout.csv` chạy một lần trên `sequence_05` | `python -m labkit --checkpoint holdout` |
| Phút 135 · T5 | `ket-qua/qc6.csv`, `ket-qua/decision.md`, `ket-qua/present.pdf`, `report/team/group_report.md`, đủ `report/team/<MSSV>_<HoTen>.md` | `python -m labkit --checkpoint submit` |
| Phút 180 · T6 | 5 slide, mỗi kết luận trỏ được về một dòng trong tệp của nhóm; mọi thành viên đã nộp link fork trên LMS | Mở URL fork trong cửa sổ ẩn danh |

`labkit` chỉ kiểm tên tệp, cột CSV, lý do ngưỡng, ngân sách lượt mở ảnh, báo cáo nhóm/cá nhân và tệp dữ liệu lọt vào Git. Coach chấm họ lỗi, khoảng frame, quyết định và bằng chứng.
