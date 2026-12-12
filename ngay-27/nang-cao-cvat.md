# 8.1 Phần nâng cao · Xưởng tính năng CVAT (điểm cộng, tối đa +10)

> Hôm nay nhóm đã thấy CVAT để lọt những lỗi gì. Hãy biến những lỗi đó thành một tính năng mà người gán nhãn ngày mai muốn dùng, làm cho nó chạy được, rồi trình diễn trong 2 phút.

Phần này **không bắt buộc**: không làm thì không bị trừ điểm. Chỉ làm khi phần chính đã đi đúng mốc, thường do vai Script hoặc Điều phối đảm nhận trong khoảng 105–135′.

## Vì sao đây là bài toán thật

Đây không phải bài tập giả định. Khoảng trống này có thật ngoài đời:

- Từ bản v2.84.0, CVAT đã chiếu được cuboid lên ảnh ngữ cảnh. Nhưng các yêu cầu tính năng như **gán nhãn đa camera theo calibration** ([cvat#11396](https://github.com/cvat-ai/cvat/issues/11396)), **nhiều khung nhìn tham chiếu** ([cvat#5227](https://github.com/cvat-ai/cvat/issues/5227)) hay **gán nhãn 2D và 3D cùng lúc** ([cvat#6417](https://github.com/cvat-ai/cvat/issues/6417)) vẫn đang được cộng đồng đề nghị.
- Nền tảng thương mại cho xe tự lái quảng cáo hơn 90 "checker" kiểm tra tự động và chế độ tô màu điểm LiDAR bằng ảnh camera ([Kognic](https://www.kognic.com/platform)). Hướng dẫn gán nhãn LiDAR khuyên giữ kích thước vật cứng không đổi suốt track và chiếu cuboid lên ảnh để kiểm ([Voxel51](https://voxel51.com/guides/lidar-annotation)).
- Đã có người viết bản sửa CVAT để chiếu cuboid lên nhiều camera có calibration ([spatial-annotation-workbench](https://github.com/RocketWill/spatial-annotation-workbench)).

Nhóm đang đứng đúng chỗ các đội công cụ gán nhãn đứng: có lỗi thật, có số liệu, cần một tính năng.

## Nhóm cũng là người dùng CVAT

Lớp đang chạy bản **Community** (mã nguồn mở, tự cài, miễn phí). Nhiều đội làm dữ liệu ngoài đời cũng dùng chính bản này. Theo [trang so sánh phiên bản của CVAT](https://www.cvat.ai/pricing/on-prem), các bản trả phí có thêm những thứ sau mà bản Community không có:

- kiểm chất lượng: *Honeypots*, *Consensus-based annotation*, *Immediate Job Feedback*, *Automatic verification and QA*;
- báo cáo: *Reports & analytics*, *Audit logs*;
- AI: *SAM 2 & SAM 3*, *CVAT AI Agents*.

Mỗi dòng trên là một gợi ý: bản nhẹ của nó có làm được trên dữ liệu lớp không? Trang so sánh cũng **không** nhắc tới kiểm tra theo quy luật vật lý (xe chạm đất, gia tốc hợp lý, hai xe không chồng lên nhau) ở bất kỳ bản nào. Đó là chỗ trống cho thẻ "Kiểm tra vật lý" bên dưới.

Người phát hiện chỗ đau tốt nhất là chính người đang dùng công cụ. Trong lúc làm phần chính, mỗi lần CVAT làm nhóm chậm hoặc bực, ghi **một dòng** vào bảng *Nhật ký chỗ đau* trong [mẫu](../templates/cvat_features.md): đang làm gì, mất bao nhiêu click hoặc giây, mong CVAT làm gì. Bảng này là nguồn thẻ tính năng tốt không kém lỗi nhãn.

## Ba bước

1. **Đề xuất.** Viết `ket-qua/cvat_features.md` từ [mẫu](../templates/cvat_features.md), gồm ≥ 3 *thẻ tính năng*. Mỗi thẻ có:
   - lỗi đã gặp hôm nay, ghi kèm số (seq / track / camera / frame), **hoặc** một chỗ đau khi dùng CVAT, ghi kèm số đo (số click, số giây, số frame phải lướt);
   - hành vi mong muốn trong CVAT;
   - CVAT hiện có gì và còn thiếu gì.
2. **Làm thật.** Chọn 1 thẻ và làm cho nó chạy trên `data/sequence_01..04`, bằng ≤ 5 dòng lệnh mà coach chạy lại được. Không cần sửa mã nguồn CVAT: một script, một trang HTML tĩnh, một bảng tính có công thức hay một task CVAT dựng lại đều được tính.
3. **Đo và trình diễn.** Ghi một con số **trước / sau**, rồi demo trực tiếp tối đa 2 phút trong slide thứ 6.

## Thực đơn tính năng

Đây là gợi ý, không phải danh sách đóng. Chọn theo sức của nhóm, hoặc dùng thẻ 🃏.

### ⭐ Khởi động (~15′, không cần biết nhiều code)

| Tên | Bắt họ lỗi | Ý tưởng | Điểm xuất phát |
| --- | --- | --- | --- |
| **Đèn tín hiệu camera** | calibration / đồng bộ | Lưới frame × camera, mỗi ô tô màu xanh / vàng / đỏ theo độ lệch hình chiếu trung vị so với ngưỡng của nhóm. Liếc qua là thấy "camXX đỏ từ frame k" | `residuals()` trong `fusion_checks_l2.py`; làm bằng bảng tính + định dạng có điều kiện cũng được |
| **Khóa kích thước** | size drift | Mỗi track có kích thước chuẩn bằng trung vị L/W/H. Liệt kê các frame lệch quá x % kèm giá trị đề xuất sửa | `size_drift()`, `labels.json` |
| **Chống lật hướng** | yaw lật | Phát hiện yaw nhảy gần 180° giữa hai frame khi xe không quay đầu, rồi đề xuất yaw đã cộng hoặc trừ 180° | cột `max_yaw_jump_deg` trong `track_health_0N.csv` |

### ⭐⭐ Vững (~30′)

| Tên | Bắt họ lỗi | Ý tưởng | Điểm xuất phát |
| --- | --- | --- | --- |
| **Task chỉ chứa frame nghi ngờ** | mọi họ lỗi | Từ `flags_0N.csv`, dựng task CVAT chỉ gồm những frame và camera bị gắn cờ. Người duyệt không phải lướt 20 frame | `build()` trong `build_cvat_task.py` (đã có `max_frames`, thêm bộ lọc frame) |
| **Bác sĩ xe đỗ / xe chạy** | phân biệt calibration và đồng bộ | Tự tách track theo tốc độ, in độ lệch trung vị theo từng camera rồi đưa ra chẩn đoán gợi ý: calibration (xe đỗ cũng lệch), đồng bộ (chỉ xe chạy lệch) hoặc chưa rõ | `moving_only()`, cột `speed_ms` |
| **Thước đo đồng thuận 2D–3D** | ghost, lệch hình chiếu | Ghép box chiếu từ cuboid với box trong `detections_2d.json` bằng IoU, rồi gắn cờ track nào có IoU < τ nhiều frame liên tiếp | `project_box()` trong `day27_geometry.py` |
| **Máy dò bóng ma** | ghost / no support | Đếm số điểm LiDAR trong từng box theo frame, vẽ sparkline và đánh dấu đoạn rơi về 0 | `points_in_box()`, `no_support()` |
| **Kiểm tra vật lý** | size, ID swap, ghost | Ba luật vật lý trên `labels.json`: (1) đáy cuboid `z − h/2` của mọi xe trong một frame phải gần cùng một mặt đất; (2) gia tốc giữa ba frame liền nhau (cách 0,1 s) không vượt mức xe thật làm được, ví dụ 10 m/s²; (3) hai cuboid cùng frame không được chồng lên nhau khi nhìn từ trên xuống | `implied_speed()` là mẫu cho luật (2); trường `x, y, z, l, w, h, yaw` trong `labels.json` |
| **Bộ định tuyến lượt mở ảnh** | tiết kiệm mắt người | Xếp hạng các ứng viên (seq, frame, camera, track) theo mức đáng mở. Đo số lỗi xác nhận được trên mỗi lượt so với cách nhóm đã làm | `flags_0N.csv`, `audit_log.csv` |

### ⭐⭐⭐ Thử thách (~45′, hợp với nhánh C)

| Tên | Ý tưởng | Điểm xuất phát |
| --- | --- | --- |
| **Tự hiệu chỉnh góc** | Quét yaw camera từ −1° đến +1° trên xe đỗ, chọn góc làm độ lệch nhỏ nhất. Ước lượng được "camXX lệch khoảng 0,6° từ frame k" rồi so với tiêu chí 0,5° | `rotate_camera()`, `project_box()` |
| **Ước lượng độ trễ** | Từ quan hệ *độ lệch px ≈ tốc độ ảnh × Δt*, ước lượng độ trễ (ms) cho từng camera, kèm khoảng tin cậy | hồi quy độ lệch theo tốc độ của nhánh C |
| **Gắn cờ ngay trong CVAT** | Đọc `flags_0N.csv`, gọi `POST /api/issues` để tạo issue tại đúng frame và vùng ảnh bị cờ, nội dung ghi luật và số liệu. Người duyệt mở tab **Issues** là thấy việc cần xem. Issue chỉ hiện trong task **ảnh 2D**, xem ghi chú bên dưới | đoạn mã mẫu bên dưới; `/api/docs` trên CVAT local |
| **Phép thử ngược** | Tự gieo một lỗi góc đã biết vào bản sao seq 01–04 (xoay `cam_to_velo` bằng `rotate_camera` từ frame k), chạy tính năng và đo tỉ lệ bắt được theo độ lớn lỗi (0,2°, 0,5°, 1°). Nhóm biết đáp án vì chính nhóm gieo | `rotate_camera()`; cách gieo trong `build()` của `build_cvat_task.py` |

> [!NOTE]
> **Gắn cờ ngay trong CVAT: giới hạn của CVAT v2.85.0.** Server nhận issue trên mọi job, nhưng giao diện chỉ hiện tab Issues cho job 2D. Job point cloud chỉ có workspace Standard 3D, nên issue gắn vào task 3D vẫn được lưu nhưng người gán nhãn không thấy. Vì vậy, gắn cờ lên một **task ảnh 2D** gồm ảnh camera của các frame bị cờ (ghép với tính năng "Task chỉ chứa frame nghi ngờ"). Lấy `position` từ `project_box()`. Mỗi ảnh mở ra để xác nhận vẫn tính 1 lượt trong `audit_log.csv`.
>
> ```python
> # pip install "cvat-sdk==<phiên bản server>"   # xem http://localhost:8080/api/server/about
> import os
> from cvat_sdk import make_client
> from cvat_sdk.api_client import models
>
> with make_client("http://localhost:8080",
>                  credentials=(os.environ["CVAT_USER"], os.environ["CVAT_PASS"])) as client:
>     client.api_client.issues_api.create(models.IssueWriteRequest(
>         job=JOB_ID, frame=FRAME,                 # frame tính trong job, bắt đầu từ 0
>         position=[x1, y1, x2, y2],               # góc trên trái, góc dưới phải (px)
>         message="calib_step camXX: lệch 12 px, flags_0N.csv dòng 7"))
> ```
>
> Lấy tài khoản từ biến môi trường, đừng ghi mật khẩu vào mã hay commit.

### 🃏 Thẻ tự do

Nhóm có ý tưởng riêng thì cứ làm. Ví dụ: phím tắt "nhảy tới cờ kế tiếp", chế độ so sánh trước/sau khi sửa, danh sách kiểm tra cho người gán nhãn mới, hay một bản mô phỏng giao diện CVAT kèm logic chạy trên số thật. Điều kiện duy nhất: tính năng phải gắn với **một lỗi thật hoặc một chỗ đau nhóm đã gặp hôm nay** và có **một con số đo được**. Một bản nhẹ của tính năng chỉ có ở CVAT trả phí (ví dụ báo cáo chất lượng theo job) cũng hợp lệ.

> [!TIP]
> **Không viết code vẫn làm được.** Nhóm Level 2 có thể làm "Đèn tín hiệu camera" bằng bảng tính đọc từ `track_health_0N.csv` hoặc `flags_0N.csv`, cộng một bản phác giao diện. Thứ được chấm là tính năng chạy được trên số thật, không phải ngôn ngữ lập trình.

## Đo "trước / sau"

Chọn **một** con số phù hợp với tính năng:

| Loại tính năng | Con số gợi ý |
| --- | --- |
| Giúp tìm lỗi nhanh hơn | Số frame hoặc lượt mở ảnh cần để xác nhận cùng số lỗi |
| Bộ lọc / cờ mới | Precision dạng "đúng / đã xem" trên seq 01–04, đặt cạnh luật cũ |
| Ước lượng (góc, độ trễ) | Sai số so với tiêu chí lô, hoặc độ ổn định giữa các track |
| Phép thử ngược | Tỉ lệ bắt được theo độ lớn lỗi gieo |

Viết con số kèm mẫu số, ví dụ "còn 6 frame phải duyệt thay vì 20 (seq 02)" hoặc "4/5 cờ đúng, luật cũ 4/9".

## Luật chơi

- **Hold-out vẫn là hold-out.** Không chạy tính năng trên `sequence_05` trước tag `lock-d27`. Tính năng mới không được thay đổi `flags_holdout.csv`.
- **Mắt người vẫn tính lượt.** Tính năng nào hiển thị ảnh camera thì mỗi lần mở vẫn ghi vào `audit_log.csv` và trừ vào quỹ 30 lượt. Hình chiếu, số liệu và biểu đồ không tốn lượt.
- **Không đẩy dữ liệu.** Mã đặt trong `ket-qua/tinh-nang/`. Không commit ảnh, ảnh chụp CVAT hay dữ liệu gói; `.gitignore` đã chặn sẵn. Kết quả ghi bằng số trong `cvat_features.md`.
- **Công cụ AI** chỉ dùng khi coach cho phép và chỉ trên mã và số liệu, không đưa ảnh vào. Ghi lại một dòng: nhóm đã kiểm gợi ý của AI bằng cách nào.

## Demo 2 phút

| Giây | Nội dung |
| --- | --- |
| 0–20 | Lỗi thật: "seq 0N, camXX, từ frame k, lệch 12 px" |
| 20–80 | Chạy trực tiếp lệnh hoặc trang của nhóm |
| 80–105 | Con số trước / sau |
| 105–120 | Còn thiếu gì, và CVAT nên làm gì |

Cuối buổi lớp bình chọn ba danh hiệu cho vui, **không cộng điểm**: *Annotator muốn dùng nhất*, *Tiết kiệm mắt người nhất*, *Sẵn sàng gửi lên GitHub nhất*. Muốn gửi đề xuất thật lên repo CVAT thì nhờ coach đọc trước và chỉ dùng số tổng hợp, không đính kèm dữ liệu lớp học.

## Chấm điểm cộng (tối đa +10)

| Phần | Điểm | Đạt khi |
| --- | ---: | --- |
| Đề xuất có căn cứ | 3 | ≥ 3 thẻ, mỗi thẻ có lỗi hoặc chỗ đau kèm số, hành vi mong muốn, và chỗ CVAT còn thiếu |
| Làm thật | 3 | Coach chạy lại được bằng ≤ 5 dòng lệnh trên seq 01–04 và thấy đúng kết quả nhóm báo |
| Số đo trước / sau | 2 | Có mẫu số, so với cách làm cũ của chính nhóm |
| Sáng tạo và trình diễn | 2 | Tính năng ngoài thực đơn hoặc ghép ≥ 2 ý tưởng; demo gọn trong 2 phút và tự nêu giới hạn |
