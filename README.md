# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

Với 5 lượt xem trong kho 60 ảnh, nhóm tìm được **1 ảnh có người nhỏ bị YOLOX-S bỏ sót** bằng cách đề xuất và **0 ảnh** bằng chọn ngẫu nhiên. [Kết quả từng lượt chọn](evidence/selected.csv) · [Tóm tắt kiểm chứng](outputs/audit_summary.json)

## Vấn đề và nghiên cứu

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

### Ba ảnh minh họa

**COCO 12120 · Hạng 2 · Ảnh có lỗi**

![Minh chứng ảnh 12120](evidence/review-12120.jpg)

Có 8 người nhỏ theo nhãn COCO. Bốn khung đỏ là người bị bỏ sót, bốn khung xanh lá là người đã ghép với dự đoán. Ảnh này đóng góp một lần vào tử số 1/5. Bản có khung dùng cùng giấy phép với ảnh nguồn. [Ảnh nguồn Flickr 3179857331 (theo metadata COCO)](https://farm4.staticflickr.com/3492/3179857331_fdd8bbd30f_z.jpg) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

**COCO 8844 · Hạng 1 · Ưu tiên nhầm**

![Minh chứng ảnh 8844](evidence/review-8844.jpg)

Khung xanh dương cao 31,42 px, confidence 0,05728, đủ để đưa ảnh vào nhóm ưu tiên. Khung vàng cao 37,37 px có confidence 0,05046, thấp nhất trong ảnh. Điểm xếp hạng lấy trên mọi khung người, nên hai tín hiệu đến từ hai khung khác nhau. Nhãn COCO ghi nhận 0 người nhỏ. Bản có khung dùng cùng giấy phép với ảnh nguồn. [CIAT · Rwanda Banana 3](https://www.flickr.com/photos/ciat/6283843124/) · [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)

**COCO 2473 · Hạng 5 · Người nhỏ đã được phát hiện**

![Minh chứng ảnh 2473](evidence/review-2473.jpg)

Khung xanh lá là người nhỏ duy nhất trong nhãn. Có dự đoán vượt ngưỡng ghép nên ảnh đóng góp 0 ca lỗi. Bản có khung dùng cùng giấy phép với ảnh nguồn. [Flickr 8510057@N02 · Mt. Washington](https://www.flickr.com/photos/8510057@N02/4377710907/) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

**Đối chiếu toàn kho.** Sau khi khóa danh sách, cùng bộ chấm tìm được 7 ảnh lỗi trong 60 ảnh. Cách đề xuất tìm được 1 trong 7 ảnh đó với ngân sách 5 lượt xem. Với mẫu ngẫu nhiên 5 ảnh không hoàn lại, xác suất gặp 0 ảnh lỗi là C(53,5)/C(60,5) ≈ 52,54%. Mức 0/5 của đối chứng vì vậy khá thường gặp. Ảnh 8844 xuất hiện trong cả hai danh sách vì cả hai cách đều được phép chọn từ toàn bộ pool. Việc trùng một ảnh vẫn giữ ngân sách 5 ảnh riêng cho từng cách.

**Giới hạn.** Một người quá nhỏ có thể hoàn toàn không tạo ra dự đoán để xếp hạng. Mặt khác, một khung nhỏ dự đoán sai cũng có thể đẩy ảnh lên đầu, như ảnh 8844. Mức chênh 20 điểm phần trăm phản ánh hiệu quả tìm ảnh để kiểm tra ở mẫu này. Thí nghiệm dùng một detector cố định và không đo mức cải thiện sau huấn luyện.

## Kiểm tra và demo

1. Từ thư mục repo, chạy `python src/audit_results.py`. Lệnh chỉ cần thư viện chuẩn Python. Nó dựng lại hai danh sách từ seed và các khung dự đoán, ghép lại nhãn đã lưu, đối chiếu CSV và kiểm tra SHA-256 của ba JPEG.
2. Mở `outputs/locked.json` cạnh `evidence/selected.csv`. Chỉ ra ảnh 12120 ở hạng 2 của phương pháp đề xuất và dòng verified tương ứng.
3. Mở `evidence/examples.html` trên máy. Giải thích vì sao bốn khung đỏ ở ảnh 12120 đóng góp đúng **một ảnh** vào tử số. Dùng ảnh 8844 để giải thích vì sao được xếp hạng cao vẫn có thể không trúng lỗi.

Kết quả lần kiểm tra được ghi trong [audit_summary.json](outputs/audit_summary.json). Trường `locked_sha256_canonical_json` là SHA-256 của hai danh sách đã chuẩn hóa JSON theo thứ tự khóa, giúp đối chiếu giữa các máy. Nếu đã tải nhãn COCO, chạy `python src/audit_results.py --annotations data/instances_val2017.json` để đối chiếu từng khung người đã lưu với tệp nguồn. Có thể dựng lại ba ảnh có khung bằng `python src/render_examples.py` sau khi cài Pillow. SHA-256 trong manifest thuộc về JPEG gốc. Nhãn COCO do COCO Consortium cung cấp theo CC BY 4.0. [Điều khoản COCO](https://cocodataset.org/#termsofuse)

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

| Thành viên | Phần việc nhóm đã xác nhận | Tệp và nội dung dùng khi demo |
|---|---|---|
| Đinh Hữu Thái An · 2A202603283 | Quản lý pipeline, model và báo cáo | [Mã chạy YOLOX](src/run_yolox_coco.py) và [danh sách đã khóa](outputs/locked.json). Giải thích thứ tự suy luận, khóa hai danh sách, rồi mới chấm. |
| Nguyễn Hữu Thịnh · 2A202603308 | Kiểm tra dữ liệu, nhãn và quyền sử dụng | [Manifest](data_manifest.csv) và ảnh 2473. Chỉ ra nguồn ảnh, giấy phép và lý do người nhỏ có nhãn này được tính là đã phát hiện. |
| Nguyễn Nhật Minh · 2A202603210 | Kiểm tra đầu ra detector và minh chứng | [Kết quả từng lượt](evidence/selected.csv) và ảnh 12120, 8844. Giải thích cách đếm một ảnh lỗi và nguyên nhân xếp hạng nhầm. |

Ở lần rà soát này, Codex hỗ trợ chỉnh mã ghép khung, chạy lại thí nghiệm, kiểm tra minh chứng và biên tập báo cáo.
