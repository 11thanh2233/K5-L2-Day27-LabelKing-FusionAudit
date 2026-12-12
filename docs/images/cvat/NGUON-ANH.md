# Nguồn ảnh CVAT

## `mot-frame-cvat-3d.png`

- **Dữ liệu:** PandaSet, cảnh 091, frame 10 (LiDAR, cuboid, ảnh camera trước và tư thế xe). Bản lấy từ mirror Hugging Face `georghess/pandaset`.
- **Bản quyền:** PandaSet © Hesai & Scale AI, phát hành theo giấy phép [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Trích dẫn:** Xiao et al., "PandaSet: Advanced Sensor Suite Dataset for Autonomous Driving", IEEE ITSC 2021.
- **Cách tạo:** nạp 18 frame LiDAR, cuboid và ảnh camera trước vào CVAT 3D 2.85.0 chạy cục bộ. Cuboid được chia thành hai nhãn `xe_do` (xe đứng yên) và `xe_chay` (xe đang chạy) theo vận tốc tính từ chính nhãn PandaSet. Chụp khung point cloud và context image có cuboid chiếu lên, cắt khung và thêm vòng số vàng.
- **Đã sửa đổi so với bản gốc:** đổi tên nhãn, cắt ảnh, thêm chú thích. Hình này không cấy lỗi.
- **Không chứa:** dữ liệu VinFast, đáp án của lab.

## `ba-camera-cung-thoi-diem.png`

- **Dữ liệu:** cùng cảnh, frame và giấy phép CC BY 4.0 như trên.
- **Cách tạo:** trong cùng task CVAT, gắn ba context image cho mỗi frame. Một ảnh dùng đúng ảnh và calibration gốc. Một ảnh được cấy lệch calibration (xoay nhẹ giá camera). Một ảnh được cấy lệch đồng bộ (ảnh lấy từ frame khác với nhãn). Chụp ba context image đúng như CVAT chiếu cuboid lên, xáo thứ tự, thêm hai ô phóng to cho mỗi ảnh.
- **Đã sửa đổi so với bản gốc:** cấy lỗi, xáo thứ tự, cắt ảnh, thêm chú thích. Lỗi là giả, không phải lỗi của bộ PandaSet. Thông số camera của PandaSet khác với dữ liệu lab.
- **Không chứa:** dữ liệu VinFast, đáp án của lab.
