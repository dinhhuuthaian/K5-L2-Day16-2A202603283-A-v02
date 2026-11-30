# Day 16 · Đề A · Tìm ảnh có người nhỏ bị bỏ sót

## 1. Vấn đề và nghiên cứu

Giả thuyết: ảnh có tín hiệu người nhỏ và điểm detector yếu có nhiều khả năng chứa ca bỏ sót hơn chọn ngẫu nhiên. Một ảnh là ca mục tiêu nếu có ít nhất một nhãn `person` cao dưới 32 px nhưng không có dự đoán `person` đạt confidence >= 0,30 và IoU >= 0,50.

## 2. Dữ liệu và quyền sử dụng

Pool gồm 20 ảnh đầu của COCO 2017 validation và nhãn `instances_val2017.json`, đặt ngoài repo tại `D:/topic-a-coco-workspace`. Đây là pool kiểm chứng nhỏ, không phải tuyên bố tổng quát. Ảnh và nhãn lấy từ COCO; trạng thái quyền sử dụng được ghi trong `data_manifest.csv`. Không commit ảnh hoặc model lớn vào repo.

## 3. Cài đặt và chạy lại

- Model: YOLOX-S ONNX, tải từ https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.onnx
- Runtime đã chạy: Python 3.12, NumPy, Pillow, ONNX Runtime.
- Cài dependency: `python -m pip install -r requirements.txt`
- Lệnh chạy thành công:

```text
python src/run_yolox_coco.py --model D:/topic-a-coco-workspace/model/yolox_s.onnx --annotations D:/topic-a-coco-workspace/annotations/instances_val2017.json --images D:/topic-a-coco-workspace/val2017 --limit 20 --output outputs/predictions.json --evidence evidence/selected.csv
```

Runner letterbox ảnh về 640x640, chạy ONNX, giải mã ba scale YOLOX-S, lọc class person, NMS và quy đổi bbox về ảnh gốc. Kết quả và checksum model nằm trong `outputs/predictions.json`.

## 4. Đối chứng và kết quả

Với cùng K=5, baseline tìm được **0/5** ảnh có lỗi, phương pháp đề xuất tìm được **0/5**. Chênh lệch là **0 điểm phần trăm**. Cả 20 ảnh đã được mở và xử lý; các danh sách đã khóa bằng seed baseline 1601 và ranking chỉ dùng dự đoán detector. Đây là kết quả trên pool 20 ảnh, không phải kết luận tổng quát.

## 5. Phân tích lỗi

Trong pool này không có ảnh nào thỏa điều kiện ca mục tiêu sau đối chiếu COCO với ngưỡng confidence 0,30 và IoU 0,50. Vì vậy kết quả không cung cấp một ca bỏ sót thật để minh họa; không suy diễn rằng detector không bỏ sót trên dữ liệu khác. Chi tiết từng bbox, nhãn người nhỏ và kết quả matching nằm trong `outputs/predictions.json`.

## 6. Demo và đóng góp

- Đinh Hữu Thái An (2A202603283): pipeline YOLOX, chạy thí nghiệm và báo cáo.
- Nguyễn Hữu Thịnh (2A202603308): kiểm tra dữ liệu, annotations và quyền sử dụng.
- Nguyễn Nhật Minh (2A202603210): kiểm tra detector output và evidence.

Minh chứng chính: `outputs/predictions.json`, `evidence/selected.csv`, `data_manifest.csv`. Trạng thái đã chuyển sang kết quả kiểm chứng trên pool 20 ảnh; không đưa dữ liệu/model lớn vào repo.
