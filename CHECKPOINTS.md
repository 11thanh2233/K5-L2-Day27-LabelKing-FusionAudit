# Chặng và điểm tự kiểm · Day 27

Hai mốc cứng: phút 80 (tag `lock-d27`) và phút 135 (khóa bài). Sequence nào chưa kiểm đến mốc cuối thì ghi "chưa kiểm" và chọn **Hold**.

| Khi nào | Bằng chứng cần có | Tự kiểm |
| --- | --- | --- |
| Phút 15 · T1 | `team.md` có vai, nhóm nói được nhân chứng nào bất đồng | `python check_setup.py --data data --cvat-url http://localhost:8080` và `python -m labkit --checkpoint team` |
| Phút 40 · T2 | `track_health_01..04.csv`, `thresholds.yaml` mỗi ngưỡng một lý do | `python -m labkit --checkpoint thresholds` |
| Phút 80 · T3 | `flags_01..04.csv` có cột checked/correct, `audit_log.csv` ≤ 30 dòng, `check_report.md` | `python -m labkit --checkpoint flags`, rồi `git tag lock-d27 && git push origin lock-d27` |
| Phút 95 · T4 | `flags_holdout.csv` chạy một lần trên sequence 05 | `python -m labkit --checkpoint holdout` |
| Phút 135 · T5 | `qc6.csv`, `decision.md`, `present.pdf` | `python -m labkit --checkpoint submit` |
| Phút 180 · T6 | 5 slide, mỗi kết luận trỏ được về một dòng trong tệp của nhóm | — |

`labkit` chỉ kiểm tên tệp, cột CSV, lý do ngưỡng, ngân sách lượt mở ảnh và tệp dữ liệu lọt vào Git. Coach chấm họ lỗi, khoảng frame, quyết định và bằng chứng.
