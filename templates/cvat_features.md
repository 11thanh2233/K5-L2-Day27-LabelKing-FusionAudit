# Xưởng tính năng CVAT · Nhóm ___

Chép file này thành `ket-qua/cvat_features.md`. Hướng dẫn đầy đủ: [ngay-27/nang-cao-cvat.md](../ngay-27/nang-cao-cvat.md).
Chỉ ghi số tổng hợp. Không dán ảnh, ảnh chụp màn hình hay nhãn gốc.

## Nhật ký chỗ đau khi dùng CVAT

Ghi trong lúc làm phần chính, mỗi lần CVAT làm nhóm chậm hoặc bực. Một dòng là đủ.

| # | Đang làm gì | Tốn bao nhiêu (click / giây / frame phải lướt) | Mong CVAT làm gì | Bản trả phí có chưa? |
| --- | --- | --- | --- | --- |
| 1 | | | | có / không / không rõ |
| 2 | | | | |
| 3 | | | | |

## Thẻ 1 · <tên tính năng>

| Mục | Nội dung |
| --- | --- |
| Nguồn | lỗi nhãn / chỗ đau số __ trong nhật ký |
| Lỗi thật hoặc chỗ đau hôm nay | seq __ · track __ · cam __ · frame __–__ · số đo: ___ (vd. lệch 9 px, size_cv 0,18, 14 click để tới frame bị cờ) |
| Họ lỗi | calibration / đồng bộ / size drift / yaw lật / ID swap / ghost / vật lý / thao tác CVAT / khác |
| Người gán nhãn đang khổ ở đâu | (1 câu) |
| Hành vi mong muốn trong CVAT | (1–2 câu, viết như user story: "Khi …, CVAT …, để …") |
| CVAT hiện có | (vd. từ v2.84.0 đã chiếu cuboid lên ảnh ngữ cảnh) |
| Còn thiếu | (link issue CVAT nếu có, vd. cvat#11396) |
| Tier | ⭐ / ⭐⭐ / ⭐⭐⭐ / 🃏 |

## Thẻ 2 · <tên tính năng>

(cùng bảng như thẻ 1)

## Thẻ 3 · <tên tính năng>

(cùng bảng như thẻ 1)

---

## Tính năng đã làm thật: thẻ số __

**Chạy lại (≤ 5 dòng, từ gốc repo):**

```bash
# ví dụ
python ket-qua/tinh-nang/<ten>.py --seq data/sequence_02 --flags ket-qua/flags_02.csv --out ket-qua/tinh-nang/<ten>_02.html
```

**Đầu ra:** (file nào, mở bằng gì, nhìn vào đâu)

**Số đo trước / sau:**

| Sequence | Trước (cách cũ của nhóm) | Sau (có tính năng) | Ghi chú |
| --- | --- | --- | --- |
| 01 | | | |
| 02 | | | |
| 03 | | | |
| 04 | | | |

**Giới hạn đã biết:** (tính năng sai khi nào, chưa thử trên gì)

**Dùng AI?** Không / Có: công cụ ___; nhóm kiểm gợi ý bằng cách ___

**Tốn lượt mở ảnh?** Không / Có: __ lượt, đã ghi trong `audit_log.csv`
