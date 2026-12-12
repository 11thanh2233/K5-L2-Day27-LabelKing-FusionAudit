# Nộp bài · Day 27

## Loại bài

**Nhóm (4–5 người).**

Cả nhóm dùng chung **một fork công khai (`public`)** từ repo Student. Một thành viên fork, đặt tên theo mẫu, mời cả nhóm làm collaborator và gửi URL HTTPS của fork để mọi người clone. **Mỗi thành viên vẫn phải tự nộp URL fork công khai đó trên LMS bằng tài khoản cá nhân.**

## Tên repo bài nộp

```text
K5-<Level>-DAY27-<TenNhom>-FusionAudit
```

Thay `<Level>` bằng level hoặc lớp Coach công bố (`L2`, `L2A`, `L2B`, `L3`, `L3A` hoặc `L3B`) và `<TenNhom>` viết liền, không dấu, không khoảng trắng.

Ví dụ: `K5-L3-DAY27-N01-FusionAudit`.

## Mốc khóa tại lớp và hạn nộp LMS (GMT+7)

1. **Phút 80 — khóa ngưỡng (`lock-d27`):** sau khi commit `TEAM.md`, `ket-qua/thresholds.yaml`, `ket-qua/flags_01..04.csv`, `ket-qua/audit_log.csv`, `ket-qua/check_report.md` và qua `python -m labkit --checkpoint flags`:

   ```sh
   git tag lock-d27
   git push origin HEAD
   git push origin lock-d27
   ```

   Coach chấm ngưỡng và hold-out tại commit mà `lock-d27` trỏ tới; ngưỡng sửa sau tag không được tính cho hold-out.

2. **Phút 135 — khóa bài tại lớp:** hoàn tất `ket-qua/flags_holdout.csv`, `ket-qua/qc6.csv`, `ket-qua/decision.md`, `ket-qua/present.pdf`, `report/team/group_report.md` và báo cáo từng thành viên `report/team/<MSSV>_<HoTen>.md`, chạy `python -m labkit --checkpoint submit`, commit và push lên fork nhóm.

3. **Hạn nộp LMS mặc định (GMT+7):**
   - Lab **ca sáng**: trước **23h59 GMT+7** cùng ngày học lab.
   - Lab **ca chiều hoặc tối**: trước **11h59 GMT+7** ngày hôm sau.
   - Nếu Key Coach công bố mốc khác trên lớp, áp dụng theo mốc đã công bố. Coach có thể xem xét gia hạn tối đa 48 giờ nếu có lý do chính đáng.

## Cấu trúc và tệp phải nộp

Không commit dữ liệu giải nén trong `data/`, zip task CVAT, ảnh camera, ảnh chụp CVAT hay mật khẩu; `.gitignore` đã chặn các tệp này. Đáp án của coach không bao giờ nằm trong fork.

| Vị trí | Nội dung | Người giữ |
| --- | --- | --- |
| `TEAM.md` | Thông tin nhóm, bảng Họ tên + MSSV + bí danh/vai trò, ghi nhận T1 | Cả nhóm |
| `ket-qua/track_health_01..04.csv`, `ket-qua/thresholds.yaml` | T2: bảng sức khỏe và 6 ngưỡng kèm `# lý do:` | Trưởng guideline |
| `ket-qua/flags_01..04.csv`, `ket-qua/audit_log.csv`, `ket-qua/check_report.md` | T3: cờ đã xác nhận, nhật ký ≤ 30 lượt, bảng precision | Người chạy lệnh, Trưởng nhật ký |
| `ket-qua/flags_holdout.csv` | T4: chạy 1 lần trên `sequence_05` sau `lock-d27` | Người chạy lệnh |
| `ket-qua/qc6.csv`, `ket-qua/decision.md` | T5: phiếu QC 6 và quyết định theo đơn vị nhỏ nhất | Trưởng QC |
| `ket-qua/present.pdf` | T6: 5 slide (không dán ảnh dữ liệu) | Điều phối |
| `report/team/group_report.md` | Báo cáo tổng hợp nhóm | Điều phối |
| `report/team/<MSSV>_<HoTen>.md` | Mỗi MSSV trong `TEAM.md` 1 báo cáo cá nhân kèm 3 câu Exit ticket (ví dụ `2A20260001_NguyenVanAn.md`) | Từng thành viên |
| `ket-qua/cvat_features.md` + `ket-qua/tinh-nang/` | Cộng điểm Xưởng tính năng CVAT (tùy chọn) | Bất kỳ |

## Checklist trước khi nộp

- [ ] Repo fork để `public`, đặt đúng tên `K5-<Level>-DAY27-<TenNhom>-FusionAudit`.
- [ ] Đã điền đủ `TEAM.md` ở gốc (có MSSV cho mọi thành viên).
- [ ] Đã push tag `lock-d27` lúc phút 80 trước khi chạy `sequence_05`.
- [ ] `python -m labkit --checkpoint submit` trả về `0` (không lỗi).
- [ ] Có đủ `report/team/group_report.md` và một tệp `report/team/<MSSV>_<HoTen>.md` cho từng MSSV (đã trả lời 3 câu Exit ticket).
- [ ] `git status --short` không chứa `data/`, `.zip`, ảnh hay mật khẩu; mở URL fork ở cửa sổ ẩn danh xem được.
- [ ] Từng thành viên đã tự nộp URL fork công khai lên LMS trước deadline `GMT+7`.
