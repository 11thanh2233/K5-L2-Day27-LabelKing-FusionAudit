# Nộp bài · Day 27

Cả nhóm dùng chung một fork. Hồ sơ nằm trong `ket-qua/`. Phút 80, sau khi commit `thresholds.yaml` và các `flags_0N.csv`:

```sh
git tag lock-d27
git push origin lock-d27
```

Coach chấm ngưỡng và hold-out tại commit mà `lock-d27` trỏ tới; ngưỡng đổi sau tag không được tính cho hold-out. Phần còn lại chấm ở commit cuối trước hạn coach công bố. Mỗi thành viên nộp link fork lên LMS.

Không commit dữ liệu trong zip của coach, zip task CVAT, ảnh camera hay ảnh chụp CVAT; `.gitignore` đã bỏ qua các loại tệp này. Đáp án của coach không bao giờ nằm trong fork.

| Task | Tệp trong `ket-qua/` | Người giữ |
| --- | --- | --- |
| T1 | `team.md` | cả nhóm |
| T2 | `track_health_01..04.csv`, `thresholds.yaml` | Trưởng guideline |
| T3 | `flags_01..04.csv`, `audit_log.csv`, `check_report.md` | Người chạy lệnh, Trưởng nhật ký |
| T4 | `flags_holdout.csv` | Người chạy lệnh |
| T5 | `qc6.csv`, `decision.md` | Trưởng QC |
| T6 | `present.pdf` | Điều phối |
| Cộng điểm | `cvat_features.md` + mã trong `ket-qua/tinh-nang/` (tùy chọn) | bất kỳ |

Exit ticket nộp cá nhân theo phiếu của coach.
