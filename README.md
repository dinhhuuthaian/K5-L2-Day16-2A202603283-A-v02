# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

## 1. Vấn đề và nghiên cứu

Nhóm kiểm tra giả thuyết: ảnh có người rất nhỏ và tín hiệu detector yếu có nhiều khả năng chứa ca bỏ sót hơn chọn ngẫu nhiên. Một ảnh được tính là ca mục tiêu khi có ít nhất một nhãn `person` cao dưới 32 px nhưng không ghép được với dự đoán `person` theo quy tắc bên dưới. Nguồn nhãn là COCO: Lin et al., *Microsoft COCO: Common Objects in Context*, ECCV 2014, https://arxiv.org/abs/1405.0312.

YOLOX-S cung cấp khung bao và điểm tin cậy theo lớp. Khung người nhỏ dự đoán được là dấu hiệu ảnh có thể chứa thêm người ở xa. Điểm yếu gợi ý mô hình đang gặp khó khăn. Hai tín hiệu này có thể lấy trước khi mở nhãn. Tham khảo [bài báo YOLOX](https://arxiv.org/abs/2107.08430) và [mã tham chiếu ONNX](https://github.com/Megvii-BaseDetection/YOLOX/blob/main/demo/ONNXRuntime/onnx_inference.py).

## Dữ liệu và phương pháp

Kho gồm 60 ảnh đầu theo ID tăng dần trong COCO val2017 có mã giấy phép 4 hoặc 5 (CC BY hoặc CC BY-SA). Manifest ghi nguồn ảnh, giấy phép theo metadata COCO và SHA-256. Việc chọn theo giấy phép và ID giới hạn tính đại diện. Ngưỡng đã được đặt trước ở lần chạy gốc. Khi rà soát, nhóm bổ sung 10 ảnh đủ điều kiện kế tiếp (vị trí 61–70) làm tập dev để kiểm thử bước ghép khung, rồi chạy lại 60 ảnh pool. Mỗi ID thuộc đúng một tập. Trên dev, bộ chấm ghi nhận 10 khung người nhỏ và 8 khung bị bỏ sót trong 2 ảnh. Các ngưỡng và danh sách chính giữ nguyên. [Kết quả dev](outputs/dev/predictions.json). Hai cách dùng chung pool và ngân sách K=5.

YOLOX-S ONNX chạy CPU, ảnh BGR trong khoảng 0–255, giữ tỷ lệ, đệm tới 640×640. Giải mã các stride 8/16/32, lấy điểm objectness nhân xác suất person, lọc từ 0,05 và NMS ở IoU 0,65. Ưu tiên ảnh có khung người dự đoán cao dưới 32 px theo kích thước gốc, sau đó xếp theo điểm người thấp nhất tăng dần (mặc định 0 nếu không có dự đoán), hòa điểm thì theo ID. Đối chứng lấy ngẫu nhiên với seed 1601. Script lưu [hai danh sách đã khóa](outputs/locked.json) trước khi đối chiếu nhãn person (category_id=1), loại iscrowd. Khi chấm, duyệt dự đoán có confidence ≥ 0,30 theo điểm giảm dần. Mỗi dự đoán ghép với một người chưa ghép có IoU cao nhất nếu IoU ≥ 0,50. Một người còn lại có khung cao dưới 32 px trong ảnh gốc là một ca bỏ sót. Đây là ngưỡng chiều cao riêng của bài lab.

## Kết quả

| Cách chọn | Ảnh có người nhỏ bị bỏ sót | Tỷ lệ |
|---|---:|---:|
| Ngẫu nhiên | 0/5 | 0% |
| Đề xuất | 1/5 | 20% |

Chênh lệch **+20 điểm phần trăm**. Mỗi ảnh đóng góp tối đa một lần vào tử số. Với K=5, một ảnh làm tỷ lệ thay đổi 20 điểm phần trăm, nên kết quả chỉ mô tả lần chạy này. [Danh sách đã kiểm](evidence/selected.csv) · [Dự đoán và nhãn đối chiếu](outputs/predictions.json).

Sau khi tải repo, mở [ba ảnh minh họa](evidence/examples.html) bằng trình duyệt. Trang dùng ba JPEG đi kèm và vẽ khung trực tiếp lên ảnh. Ảnh **12120** có 8 người nhỏ theo nhãn, detector bỏ sót 4. Ảnh **8844** đứng đầu danh sách đề xuất dù không có nhãn người nhỏ. Ảnh **2473** có một người nhỏ và detector đã tìm thấy. Hai ví dụ sau cho thấy khung nhỏ hoặc điểm yếu chỉ là tín hiệu sàng lọc.

**Đối chiếu toàn kho.** Sau khi khóa danh sách, cùng bộ chấm tìm được 7 ảnh lỗi trong 60 ảnh. Cách đề xuất tìm được 1 trong 7 ảnh đó với ngân sách 5 lượt xem. Với mẫu ngẫu nhiên 5 ảnh không hoàn lại, xác suất gặp 0 ảnh lỗi là C(53,5)/C(60,5) ≈ 52,54%. Mức 0/5 của đối chứng vì vậy khá thường gặp. Ảnh 8844 xuất hiện trong cả hai danh sách vì cả hai cách đều được phép chọn từ toàn bộ pool. Việc trùng một ảnh vẫn giữ ngân sách 5 ảnh riêng cho từng cách.

**Giới hạn.** Một người quá nhỏ có thể hoàn toàn không tạo ra dự đoán để xếp hạng. Mặt khác, một khung nhỏ dự đoán sai cũng có thể đẩy ảnh lên đầu, như ảnh 8844. Mức chênh 20 điểm phần trăm phản ánh hiệu quả tìm ảnh để kiểm tra ở mẫu này. Thí nghiệm dùng một detector cố định và không đo mức cải thiện sau huấn luyện.

## Kiểm tra và demo

1. Từ thư mục repo, chạy `python src/audit_results.py`. Lệnh chỉ cần thư viện chuẩn Python. Nó dựng lại hai danh sách từ seed và các khung dự đoán, ghép lại nhãn đã lưu, đối chiếu CSV và kiểm tra SHA-256 của ba JPEG.
2. Mở `outputs/locked.json` cạnh `evidence/selected.csv`. Chỉ ra ảnh 12120 ở hạng 2 của phương pháp đề xuất và dòng verified tương ứng.
3. Mở `evidence/examples.html` trên máy. Giải thích vì sao bốn khung đỏ ở ảnh 12120 đóng góp đúng **một ảnh** vào tử số. Dùng ảnh 8844 để giải thích vì sao được xếp hạng cao vẫn có thể không trúng lỗi.

## Chạy lại từ thư mục repo

Dùng Python 3.13, NumPy 2.1.3, Pillow 11.0.0 và ONNX Runtime 1.32.0 như lần chạy đã ghi. Cần mạng ở bước chuẩn bị. Tạo thư mục `models` và tải [YOLOX-S ONNX 0.1.1rc0](https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.onnx) vào `models/yolox_s.onnx`. SHA-256 của model nằm trong predictions.json.

```sh
python -m pip install -r requirements.txt
python src/prepare_coco.py
python src/run_yolox_coco.py --model models/yolox_s.onnx --annotations data/instances_val2017.json --images data/val2017 --offset 60 --limit 10 --output outputs/dev/predictions.json --evidence outputs/dev/selected.csv
python src/run_yolox_coco.py --model models/yolox_s.onnx --annotations data/instances_val2017.json --images data/val2017 --limit 60 --output outputs/predictions.json
python src/audit_results.py
```

## Đóng góp

- Đinh Hữu Thái An (2A202603283): quản lý pipeline, model và báo cáo.
- Nguyễn Hữu Thịnh (2A202603308): kiểm tra dữ liệu/annotations và quyền sử dụng.
- Nguyễn Nhật Minh (2A202603210): kiểm tra detector output và evidence.

Ở lần rà soát này, Codex hỗ trợ chỉnh mã ghép khung, chạy lại thí nghiệm, kiểm tra minh chứng và biên tập báo cáo.
