# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

## 1. Vấn đề và nghiên cứu

Nhóm kiểm tra giả thuyết: ảnh có người rất nhỏ và tín hiệu detector yếu có nhiều khả năng chứa ca bỏ sót hơn chọn ngẫu nhiên. Một ảnh được tính là ca mục tiêu khi có ít nhất một nhãn `person` cao dưới 32 px nhưng không có dự đoán `person` đạt confidence >= 0,30 và IoU >= 0,50. Nguồn nhãn là COCO: Lin et al., *Microsoft COCO: Common Objects in Context*, ECCV 2014, https://arxiv.org/abs/1405.0312.

YOLOX-S cung cấp khung bao và điểm tin cậy theo lớp. Khung người nhỏ dự đoán được là dấu hiệu ảnh có thể chứa thêm người ở xa. Điểm yếu gợi ý mô hình đang gặp khó khăn. Hai tín hiệu này có thể lấy trước khi mở nhãn. Tham khảo [bài báo YOLOX](https://arxiv.org/abs/2107.08430) và [mã tham chiếu ONNX](https://github.com/Megvii-BaseDetection/YOLOX/blob/main/demo/ONNXRuntime/onnx_inference.py).

## Dữ liệu và phương pháp

Kho gồm 60 ảnh đầu theo ID tăng dần trong COCO val2017 có mã giấy phép 4 hoặc 5 (CC BY hoặc CC BY-SA). Manifest ghi nguồn ảnh, giấy phép theo metadata COCO và SHA-256. Việc chọn theo giấy phép và ID giới hạn tính đại diện. Ngưỡng được đặt trước, không tinh chỉnh trên pool, không dùng tập dev. Hai cách dùng chung pool và ngân sách K=5.

YOLOX-S ONNX chạy CPU, ảnh BGR trong khoảng 0–255, giữ tỷ lệ, đệm tới 640×640. Giải mã các stride 8/16/32, lấy điểm objectness nhân xác suất person, lọc từ 0,05 và NMS ở IoU 0,65. Ưu tiên ảnh có khung người dự đoán cao dưới 32 px theo kích thước gốc, sau đó xếp theo điểm người thấp nhất tăng dần (mặc định 0 nếu không có dự đoán), hòa điểm thì theo ID. Đối chứng lấy ngẫu nhiên với seed 1601. Script lưu [hai danh sách đã khóa](outputs/locked.json) trước khi đối chiếu nhãn person (category_id=1), loại iscrowd.

## Kết quả

| Cách chọn | Ảnh có người nhỏ bị bỏ sót | Tỷ lệ |
|---|---:|---:|
| Ngẫu nhiên | 0/5 | 0% |
| Đề xuất | 1/5 | 20% |

Chênh lệch **+20 điểm phần trăm**. Mỗi ảnh đóng góp tối đa một lần vào tử số. Với K=5, một ảnh làm tỷ lệ thay đổi 20 điểm phần trăm, nên kết quả chỉ mô tả lần chạy này. [Danh sách đã kiểm](evidence/selected.csv) · [Dự đoán và nhãn đối chiếu](outputs/predictions.json).

[Mở ba ảnh minh họa](evidence/examples.html) trong trình duyệt có kết nối mạng. Ảnh **12120** có 8 người nhỏ theo nhãn, detector bỏ sót 4. Ảnh **8844** đứng đầu danh sách đề xuất dù không có nhãn người nhỏ. Ảnh **2473** có một người nhỏ và detector đã tìm thấy. Hai ví dụ sau cho thấy khung nhỏ hoặc điểm yếu chỉ là tín hiệu sàng lọc.

## Chạy lại từ thư mục repo

Dùng Python 3.13, NumPy 2.1.3, Pillow 11.0.0 và ONNX Runtime 1.32.0 như lần chạy đã ghi. Cần mạng ở bước chuẩn bị. Tạo thư mục `models` và tải [YOLOX-S ONNX 0.1.1rc0](https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.onnx) vào `models/yolox_s.onnx`. SHA-256 của model nằm trong predictions.json.

```sh
python -m pip install -r requirements.txt
python src/prepare_coco.py
python src/run_yolox_coco.py --model models/yolox_s.onnx --annotations data/instances_val2017.json --images data/val2017 --limit 60 --output outputs/predictions.json
```

## Đóng góp

- Đinh Hữu Thái An (2A202603283): quản lý pipeline, model và báo cáo.
- Nguyễn Hữu Thịnh (2A202603308): kiểm tra dữ liệu/annotations và quyền sử dụng.
- Nguyễn Nhật Minh (2A202603210): kiểm tra detector output và evidence.
