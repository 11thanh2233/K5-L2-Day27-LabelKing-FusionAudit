<h1 align="center">Day 27 · Kiểm định hợp nhất Camera–LiDAR</h1>

<p align="center">
  <img alt="CVAT 3D ≥2.84" src="https://img.shields.io/badge/CVAT_3D-%E2%89%A52.84-1a3355?style=flat-square">
  <img alt="5 sequence × 3 camera" src="https://img.shields.io/badge/D%E1%BB%AF_li%E1%BB%87u-5_sequence_%C3%97_3_camera-2e548a?style=flat-square">
  <img alt="Ngân sách 30 lượt mở ảnh" src="https://img.shields.io/badge/Ng%C3%A2n_s%C3%A1ch-30_l%C6%B0%E1%BB%A3t_m%E1%BB%9F_%E1%BA%A3nh-b54708?style=flat-square">
  <img alt="Buổi 180 phút" src="https://img.shields.io/badge/Bu%E1%BB%95i-180_ph%C3%BAt-2f8f5b?style=flat-square">
  <img alt="Rubric 100 điểm" src="https://img.shields.io/badge/Rubric-100_%C4%91i%E1%BB%83m-667085?style=flat-square">
</p>

<h3 align="center">Ảnh, điểm LiDAR và cuboid không khớp nhau.<br><em>Nguồn nào sai, ở camera nào, từ frame nào?</em></h3>

<p align="center"><a href="docs/lab-day27.html"><b>Mở bài lab đầy đủ (HTML)</b></a></p>

---

## Bài này làm gì

Một đợt thu thập được bàn giao kèm cuboid 3D có track ID, nhật ký calibration và dữ liệu cảm biến. Nhóm là đội kiểm định độc lập: đo bằng script, chỉ mở ảnh ở nơi số liệu gợi ý có vấn đề, gán nguyên nhân gốc và quyết định cho từng camera × sequence. Không có nhãn chuẩn và không ai cho biết có bao nhiêu lỗi.

| Quyết định | Khi nào |
| --- | --- |
| **Release** | Số đo trong ngưỡng, lượt mở ảnh không thấy lỗi |
| **Hold** | Có dấu hiệu nhưng chưa đủ bằng chứng, cần điều kiện kiểm thêm |
| **Rework** | Lỗi đã xác nhận, ghi nguyên nhân gốc LBL / MDL / SNS / PRC |

Sau buổi này, bạn làm được:

- Tách lỗi calibration khỏi lỗi đồng bộ thời gian bằng xe đỗ và xe chạy.
- Đọc bảng sức khỏe track để tìm size drift, yaw lật, ID swap, ghost.
- Đặt ngưỡng có lý do và tiêu ngân sách mở ảnh ở nơi số liệu chỉ tới.
- Viết quyết định lô có điều kiện, kiểm được trên sequence giữ lại.

<p align="center"><img src="docs/images/calib-vs-sync.svg" alt="Lệch calibration và lệch đồng bộ thời gian" width="720"></p>

## Bắt đầu ở đây

| Bạn muốn làm gì? | Mở gì trước? | Bạn làm ra gì? |
| --- | --- | --- |
| Hiểu bài và lịch buổi | [docs/lab-day27.html](docs/lab-day27.html) | Biết sáu chặng và mốc nộp |
| Chạy từng chặng | [ngay-27/lab-27.md](ngay-27/lab-27.md) | `ket-qua/` theo mốc |
| Theo dõi mốc giờ | [CHECKPOINTS.md](CHECKPOINTS.md) · [đồng hồ](docs/lab/timer-lab-27.html) | Mốc qua `labkit --checkpoint` |
| Chia vai trong nhóm | [TEAM.md](TEAM.md) | `ket-qua/team.md` |
| Biết cách chấm | [RUBRIC.md](RUBRIC.md) | — |
| Giữ đúng quy định dữ liệu | [RULES.md](RULES.md) | Không commit dữ liệu |
| Nộp bài | [SUBMISSION.md](SUBMISSION.md) | Tag `lock-d27` |

## Hướng dẫn bằng hình · Thử nhìn trước khi mở lời giải

Hai hình dưới đây là ảnh chụp CVAT 3D thật, chạy trên dữ liệu công khai PandaSet (cảnh 091). Hình A cho thấy CVAT ghép point cloud với ảnh camera thế nào. Hình B đặt ba ảnh camera cạnh nhau, trong đó có lỗi được cấy có chủ đích. Không hình nào dùng dữ liệu VinFast. Camera của PandaSet có thông số khác với dữ liệu lab, nên số pixel trong lời giải chỉ để minh họa. Nguồn và giấy phép ghi ở [docs/images/cvat/NGUON-ANH.md](docs/images/cvat/NGUON-ANH.md).

### A · Một frame trong CVAT 3D

![Ảnh chụp CVAT 3D. Bên trái là point cloud LiDAR nhìn xiên với hộp đỏ cho xe đang chạy và hàng hộp xanh cho bãi xe đỗ bên phải đường. Bên phải là ảnh camera trước cùng frame, với các hộp đó được chiếu lên ảnh. Năm vòng số vàng đánh dấu xe thu dữ liệu, bãi xe đỗ, xe đang chạy và các hộp tương ứng trên ảnh.](docs/images/cvat/mot-frame-cvat-3d.png)

| Số | Nhìn gì |
| --- | --- |
| 1 | Tâm các vòng tròn LiDAR là xe thu dữ liệu. |
| 2 | Hàng hộp xanh `xe_do`: bãi xe đứng yên bên phải đường. |
| 3 | Hộp đỏ `xe_chay`: xe đang chạy cùng chiều. |
| 4 | Cùng một xe chạy, nhìn trên ảnh camera. Hộp ôm vừa thân xe. |
| 5 | Hàng xe đỗ của số 2, nhìn trên ảnh camera. |

**Thử nhìn:** Hộp ở số 4 và số 5 do ai vẽ lên ảnh, người gán nhãn hay CVAT? Nếu calibration của camera này sai, cái gì trong hình sẽ đổi: point cloud, cuboid 3D hay hộp trên ảnh?

<details>
<summary>Mở lời giải · Hộp trên ảnh đến từ đâu</summary>

Người gán nhãn chỉ vẽ cuboid trong không gian 3D, khớp với điểm LiDAR. CVAT lấy cuboid đó, đổi sang hệ tọa độ camera bằng ngoại tham số (vị trí, góc đặt camera), rồi chiếu lên ảnh bằng nội tham số (tiêu cự, tâm ảnh). Nếu calibration sai thì **chỉ hộp trên ảnh** dời đi. Point cloud và cuboid 3D vẫn y nguyên.

Vì vậy khi hộp ôm khít điểm LiDAR mà vẫn lệch trên ảnh, đừng vội sửa nhãn. Nghi calibration hoặc đồng bộ thời gian trước. Hình B giúp tách hai nguyên nhân này.

</details>

### B · Ba ảnh camera, cùng một thời điểm

![Ba ảnh camera trước của cùng một frame, xếp dọc và đánh số Ảnh 1, Ảnh 2, Ảnh 3. Mỗi ảnh có cuboid do CVAT chiếu lên. Bên phải mỗi ảnh có hai ô phóng to: một xe sedan đang chạy ở làn trái và hàng xe đỗ phía sau xe minivan.](docs/images/cvat/ba-camera-cung-thoi-diem.png)

Một ảnh khớp, một ảnh lệch calibration, một ảnh lệch đồng bộ thời gian. Mẹo: so xe đỗ với xe chạy, như sơ đồ [calib-vs-sync.svg](docs/images/calib-vs-sync.svg).

**Thử nhìn:** Ảnh nào là ảnh nào? Nhìn hai ô phóng to trước, rồi mới nhìn ảnh lớn. Ghi lại lý do của bạn bằng một câu cho mỗi ảnh.

<details>
<summary>Mở lời giải · Khớp, lệch calibration, lệch đồng bộ</summary>

| Ảnh | Xe đỗ | Xe chạy | Kết luận |
| --- | --- | --- | --- |
| 2 | Khớp | Khớp | **Khớp.** Dùng làm mốc để so. |
| 3 | Dời sang trái | Dời sang trái, cùng một khoảng | **Lệch calibration.** Giá camera bị xoay nhẹ, nên mọi hộp dời khoảng 34 px trên ảnh này, bất kể xe đỗ hay chạy. |
| 1 | Khớp | Hộp tụt lại sau thân xe | **Lệch đồng bộ.** Ảnh và nhãn lệch nhau 0,2 s. Xe đỗ không di chuyển nên vẫn khớp. Xe chạy đã đi thêm 2,4–3,4 m trong khoảng đó, nên hộp trượt khỏi thân xe. |

Lệch calibration không phụ thuộc vận tốc: xe đỗ và xe chạy lệch như nhau. Lệch đồng bộ tăng theo vận tốc: xe đỗ khớp, xe càng nhanh càng lệch. Khi làm lab, đo cả hai nhóm xe trước khi mở ảnh.

</details>

## Chuẩn bị (trước buổi)

1. Fork repo này về tài khoản của một thành viên, thêm cả nhóm làm collaborator, mỗi người clone fork.
2. Cài phụ thuộc và kiểm máy:

   ```sh
   python -m pip install -r requirements.txt
   python check_setup.py
   ```

3. CVAT local tại `http://localhost:8080` như Day 12–13. Cần **v2.84.0 trở lên** để CVAT chiếu cuboid 3D lên ảnh camera. Bản cũ hơn thì chạy `bash scripts/upgrade_cvat.sh <thư-mục-cvat>` (sao lưu volume trước, in lệnh khôi phục).
4. Đầu buổi coach phát zip gói thực hành. Giải nén vào `data/` (đã nằm trong `.gitignore`):

   ```sh
   python check_setup.py --data data --cvat-url http://localhost:8080
   ```

5. Tạo task 3D trong CVAT cho từng sequence, đặt tên `D27-<NHOM>-seq0N`. Zip ghi ra ngoài repo:

   ```sh
   python scripts/build_cvat_task.py --seq data/sequence_01 --out ../d27-cvat/seq01.zip
   ```

## Lịch 180 phút

```mermaid
gantt
  dateFormat mm
  axisFormat %M′
  T1 Ba nhân chứng       :t1, 00, 15m
  T2 Sức khỏe track, ngưỡng :t2, after t1, 25m
  T3 Bộ kiểm tra, xác nhận cờ :t3, after t2, 40m
  T4 Sequence kiểm tra   :crit, t4, after t3, 15m
  T5 Nguyên nhân, QC 6, quyết định :t5, after t4, 40m
  T6 Trình bày, chất vấn :t6, after t5, 45m
```

| Phút | Task | Nộp trong `ket-qua/` |
| --- | --- | --- |
| 0–15 | T1 Ba nhân chứng | `team.md` |
| 15–40 | T2 Sức khỏe track, chọn ngưỡng | `track_health_01..04.csv`, `thresholds.yaml` |
| 40–80 | T3 Chạy bộ kiểm tra, xác nhận cờ | `flags_01..04.csv`, `audit_log.csv`, `check_report.md` |
| 80–95 | T4 Tag `lock-d27`, chạy một lần trên sequence 05 | `flags_holdout.csv` |
| 95–135 | T5 Nguyên nhân gốc, Phiếu QC 6, quyết định | `qc6.csv`, `decision.md`, `present.pdf` |
| 135–180 | T6 Trình bày 6′ + chất vấn 3′ mỗi nhóm | — |

## Làm lab

| Công cụ | Dùng để | Giới hạn |
| --- | --- | --- |
| `python -m labkit --health sequence_0N` | Bảng sức khỏe track: tốc độ, size_cv, yaw jump, độ lệch hình chiếu | Không giới hạn |
| `scripts/fusion_checks_l2.py` | 6 luật viết sẵn, xuất `flags_0N.csv` | Không giới hạn; nhánh A chỉ sửa ngưỡng |
| `scripts/thresholds.yaml` | Ngưỡng mặc định; bản của nhóm nằm ở `ket-qua/thresholds.yaml` | `calib_deg: 0.5` là tiêu chí lô, không đổi |
| CVAT local | Xem cuboid chiếu lên ảnh 3 camera | **30 lượt mở ảnh** cho cả nhóm |
| `python -m labkit --checkpoint <mốc>` | Soát tên tệp, cột CSV, ngân sách, rò dữ liệu | Không chấm nội dung |

> [!IMPORTANT]
> Mắt người là tài nguyên đắt. Mỗi lượt mở ảnh (bộ sequence, frame, camera mới) gắn với một `track_id` và ghi một dòng vào `audit_log.csv`. Tối đa 3 lượt mỗi track, 10 lượt mỗi sequence, 30 lượt cả nhóm. Chạy script không tốn lượt.

Ba nhánh dùng chung dữ liệu và rubric: **A Cơ bản** chỉ chỉnh ngưỡng; **B Vững** thêm 2 luật từ `rule_template()` và bảng xe đỗ / xe chạy; **C Giỏi** thêm CUSUM, hồi quy độ lệch theo tốc độ và recall có mẫu số.

## Số tham chiếu

| Đại lượng | Giá trị |
| --- | --- |
| Tiêu cự (cả 3 camera) | fx = fy = 1000 px, ảnh 1920×1020 |
| 0,5° xoay camera | ≈ 9 px ở tâm ảnh (1000·tan 0,5°) |
| 0,8° xoay camera | ≈ 14 px |
| Nhịp frame | 0,1 s/frame (10 Hz), 20 frame mỗi sequence |
| Camera trong gói | cam01, cam03, cam05 |

CVAT bỏ qua méo ống kính, nên gần mép ảnh hình chiếu lệch thêm. Detection 2D trong gói là bản mô phỏng (hình chiếu thật cộng nhiễu ~1 px), không phải detector thật.

## Chấm và nộp

100 điểm theo [RUBRIC](RUBRIC.md), cộng tối đa 10 cho `cvat_features.md`. Lúc phút 80 tạo tag `lock-d27`; coach chấm commit tag trỏ tới cho phần ngưỡng và hold-out. Nộp link fork lên LMS theo [SUBMISSION](SUBMISSION.md).

## Bản đồ repo

```text
README.md  RUBRIC.md  RULES.md  CHECKPOINTS.md  TEAM.md  SUBMISSION.md
check_setup.py  requirements.txt
labkit/            tự kiểm theo mốc (--checkpoint) và bảng sức khỏe (--health)
scripts/           fusion_checks_l2.py, day27_geometry.py, build_cvat_task.py, thresholds.yaml, upgrade_cvat.sh
templates/         khuôn team.md, thresholds.yaml, flags/audit_log/qc6 CSV, check_report.md, decision.md
ngay-27/           lab-27.md (sổ lệnh), phieu-ca-nhan.md
docs/lab/          timer-lab-27.html
tests/             kiểm labkit
ket-qua/           hồ sơ nộp
```
