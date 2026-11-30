# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

## 1. Vấn đề và nghiên cứu

Nhóm kiểm tra giả thuyết: ảnh có người rất nhỏ và tín hiệu detector yếu có nhiều khả năng chứa ca bỏ sót hơn chọn ngẫu nhiên. Một ảnh được tính là ca mục tiêu khi có ít nhất một nhãn `person` cao dưới 32 px nhưng không có dự đoán `person` đạt confidence >= 0,30 và IoU >= 0,50. Nguồn nhãn là COCO: Lin et al., *Microsoft COCO: Common Objects in Context*, ECCV 2014, https://arxiv.org/abs/1405.0312.

## 2. Dữ liệu và quyền sử dụng

Smoke test dùng 20 ảnh đầu trong COCO 2017 validation và annotations `instances_val2017.json`. Pool/dev phải được tách trước khi khóa danh sách; bản chạy hiện tại dùng 20 ảnh làm pool smoke test, chưa tuyên bố kết quả tổng quát. COCO annotations và ảnh được tải từ nguồn chính thức. `data_manifest.csv` ghi quyền ở trạng thái `review` cho tới khi nhóm kiểm điều khoản chia sẻ; không commit ảnh/model lớn vào repo.

## 3. Cài đặt và chạy lại

- Model: YOLOX-S ONNX: https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.onnx
- Runtime: Python 3.12, ONNX Runtime, Pillow, NumPy.
- Cài dependency: `python -m pip install -r requirements.txt`
- Đặt model ngoài repo ở `D:/topic-a-coco-workspace/model/yolox_s.onnx` và dữ liệu ở `D:/topic-a-coco-workspace/`.
- Chạy: `python src/run_yolox_coco.py --model D:/topic-a-coco-workspace/model/yolox_s.onnx --annotations D:/topic-a-coco-workspace/annotations/instances_val2017.json --images D:/topic-a-coco-workspace/val2017 --limit 20 --output outputs/predictions.json`

Script smoke test kiểm tra input model và khả năng mở đủ ảnh. Bước giải mã output detector, NMS và xác minh nhãn cần hoàn tất trước khi công bố hit-rate.

## 4. Đối chứng và kết quả

Thiết kế dùng cùng K=5: baseline chọn ngẫu nhiên seed 1601; proposed ưu tiên tín hiệu người nhỏ/điểm detector thấp. Lần chạy trước cho kết quả 0/20 tệp ảnh do sai đường dẫn, không phải hit-rate. Sau khi chạy đúng đường dẫn, chỉ ghi `b/5` và `p/5` sau khi có prediction boxes và đối chiếu nhãn; hiện chưa thay số giả. Danh sách tạm nằm ở `evidence/selected.csv` và vẫn có `PENDING`.

## 5. Phân tích lỗi và bước tiếp theo

Lỗi đã gặp là đường dẫn `/tmp` bị chuyển sai khi chạy Python trên Windows, khiến runner mở được annotations nhưng không thấy ảnh. Đã chuyển workspace sang `D:/topic-a-coco-workspace`. Bước tiếp theo là thêm preprocessing, inference output, decode/NMS và sinh khung người trước khi khóa danh sách; sau đó đối chiếu các bbox nhỏ với COCO.

## 6. Demo và đóng góp

- Đinh Hữu Thái An (2A202603283): quản lý pipeline, model và báo cáo.
- Nguyễn Hữu Thịnh (2A202603308): kiểm tra dữ liệu/annotations và quyền sử dụng.
- Nguyễn Nhật Minh (2A202603210): kiểm tra detector output và evidence.

Cấu trúc tái lập: `src/run_yolox_coco.py`, `run_all.sh`, `evidence/selected.csv`, `data_manifest.csv`, `outputs/`. Trạng thái vẫn `partial` cho tới khi có prediction thật và 10 dòng selected được xác minh.
