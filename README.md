# Đề A · Tìm ảnh có người nhỏ bị YOLOX-S bỏ sót

Với ngân sách xem 20 ảnh trong một kho mới gồm 200 ảnh COCO val2017, cách đề xuất tìm được **12 ảnh lỗi (60%)**, còn chọn ngẫu nhiên tìm được **4 ảnh lỗi (20%)**. Hai cách chọn dùng cùng detector, kho ảnh, ngân sách và bộ chấm. [40 lượt chọn](outputs/holdout/selected.csv) · [Tóm tắt kiểm chứng](outputs/audit_summary.json)

## Câu hỏi và quy tắc chấm

Khi chưa có nhãn, nhóm có thể dùng các khung người nhỏ mà detector dự đoán với độ tin cậy thấp để ưu tiên ảnh đáng kiểm tra hay không? Một ảnh là ca mục tiêu nếu còn ít nhất một người theo nhãn COCO có khung cao **dưới 32 px trên ảnh gốc** bị YOLOX-S bỏ sót. Mỗi ảnh đóng góp tối đa một lần vào tử số.

YOLOX-S ONNX chạy CPU, đầu vào BGR đệm tới 640×640. Điểm người bằng objectness nhân xác suất lớp person. Pipeline giữ dự đoán từ 0,05, áp dụng NMS ở IoU 0,65 rồi quy khung về ảnh gốc. Khi chấm, bỏ nhãn crowd, duyệt dự đoán person có điểm ≥ 0,30 theo điểm giảm dần và ghép một-một với nhãn người chưa ghép có IoU cao nhất nếu IoU ≥ 0,50. Ngưỡng chiều cao là định nghĩa riêng của bài. [Mã suy luận](src/run_yolox_coco.py) · [Bộ chấm](src/matching.py) · [YOLOX](https://arxiv.org/abs/2107.08430)

## Từ thí điểm đến kiểm tra trên ảnh mới

| Giai đoạn | Dữ liệu và quyết định | Kết quả |
|---|---|---|
| Thí điểm | 60 ảnh COCO đầu theo ID có giấy phép 4/5. Với K=5, ưu tiên ảnh có khung người nhỏ rồi lấy điểm thấp nhất trên mọi khung người. | Đề xuất 1/5, ngẫu nhiên 0/5. Ảnh 8844 xếp đầu do tín hiệu kích thước và điểm thấp nhất đến từ hai khung khác nhau. [Ba ca thí điểm](evidence/examples.html) |
| Chọn phương pháp trên dev | Dùng 10 ảnh đủ điều kiện kế tiếp, đã tách riêng sau lần thí điểm. So sánh hai cách trong cùng ngân sách 5 ảnh. Cách A xét điểm của mọi khung người. Cách B chỉ xét điểm của khung người nhỏ. | A và B đều tìm được 2/5. Theo quy tắc phá hòa, chọn B để cả hai tín hiệu cùng mô tả khung nhỏ. Dev cho kết quả hòa và chỉ có 10 ảnh. [Quyết định và thứ hạng trên dev](outputs/holdout/protocol.json) |
| Đánh giá chính | Lọc COCO val2017 theo giấy phép 4/5, loại 70 ID trên và 220 ID từng dùng trong repo Minh. Từ danh sách còn lại sắp theo ID, lấy ngẫu nhiên 200 ảnh không hoàn lại bằng seed 261201. | Chốt B, K=20, seed đối chứng 1602 và ngưỡng chấm trước khi suy luận. Hai danh sách được commit trước khi mở nhãn để chấm. [Giao thức](https://github.com/dinhhuuthaian/K5-L2-Day16-2A202603283-A-v02/commit/632da96) · [Commit khóa danh sách](https://github.com/dinhhuuthaian/K5-L2-Day16-2A202603283-A-v02/commit/f9fa827) |

Quy tắc B ưu tiên mọi ảnh có ít nhất một khung người dự đoán cao dưới 32 px. Trong nhóm đó, xếp theo confidence thấp nhất của các khung nhỏ, từ thấp đến cao. Nếu hòa, xếp theo ID tăng dần. Các ảnh còn lại xếp sau theo ID. Đối chứng lấy 20 ID ngẫu nhiên không hoàn lại từ cùng kho. Xếp hạng chỉ dùng dự đoán. [Mã xếp hạng và lấy mẫu](src/holdout.py) · [Hai danh sách đã khóa](outputs/holdout/locked.json)

## Kết quả và đối chứng

| Cách chọn | Ảnh lỗi / ảnh đã chọn | Tỷ lệ trúng | Số ảnh lỗi tìm được trong tổng số 24 |
|---|---:|---:|---:|
| Đề xuất | 12/20 | 60% | 12/24 |
| Ngẫu nhiên, seed 1602 | 4/20 | 20% | 4/24 |

**Cùng 20 lượt xem, phương pháp tìm thêm 8 ảnh lỗi, chênh 40 điểm phần trăm.** Sau khi khóa danh sách, chấm toàn bộ kho cho thấy 24/200 ảnh có lỗi. Đề xuất thu được một nửa số ảnh lỗi khi xem 10% kho. [Dự đoán và khung nhãn](outputs/holdout/predictions.json) · [Kết quả từng lượt](outputs/holdout/selected.csv)

Nếu lấy ngẫu nhiên 20 ảnh không hoàn lại từ kho cố định có 24 ảnh lỗi, số ảnh lỗi X tuân theo phân phối siêu bội (N=200, M=24, K=20). Kỳ vọng là 2,4 ảnh. Phân vị 2,5% và 97,5% lần lượt là 0 và 5 ảnh. Kết quả ngẫu nhiên 4 ảnh nằm trong khoảng này. Xác suất chọn ngẫu nhiên trúng **ít nhất 12 ảnh** là **3,40 × 10⁻⁸**, tính bằng tổng C(24,j) × C(176,20−j) / C(200,20) với j từ 12 đến 20. Đây là xác suất trên kho đã đo. Mức cải thiện khi chuyển camera, đổi detector hoặc huấn luyện lại vẫn cần một thí nghiệm riêng. [Kết quả tính chính xác](outputs/audit_summary.json)

### Ba ảnh từ lần đánh giá chính

**Hạng 1 · COCO 207844.** Có 7 người nhỏ theo nhãn. Bốn khung đỏ đánh dấu người bị bỏ sót, ba khung xanh lá đánh dấu người đã ghép. Ảnh đóng góp một ca vào tử số 12. [Living it Up in Neat Rows · mikecogh](https://www.flickr.com/photos/mikecogh/5329457343/) · [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)

![Bốn người nhỏ bị bỏ sót trên ảnh 207844](evidence/review-207844.jpg)

**Hạng 3 · COCO 356387.** Trong 9 người nhỏ có nhãn, 5 người bị bỏ sót. Ảnh cho thấy detector có thể phát hiện một số người nhỏ và vẫn bỏ sót những người khác trong cùng cảnh. [April in Paris 1999 · krossbow](https://www.flickr.com/photos/krossbow/3055048577/) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

![Năm khung người bị bỏ sót trên ảnh 356387](evidence/review-356387.jpg)

**Hạng 7 · COCO 282298.** Khung xanh dương là dự đoán người nhỏ khiến ảnh được ưu tiên. COCO ghi nhận 0 người nhỏ, nên lượt xem này thu được 0 ca lỗi theo bộ chấm. Ngược lại, nếu detector hoàn toàn không sinh khung nhỏ thì một ảnh có lỗi thật cũng có thể bị xếp muộn. [Zürich, Switzerland · jasonparis](https://www.flickr.com/photos/jasonparis/5495196957/) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

![Các khung người nhỏ dự đoán trên ảnh 282298](evidence/review-282298.jpg)

Các hình đã được thêm khung và dùng cùng giấy phép với ảnh nguồn. Manifest ghi nguồn, giấy phép theo metadata COCO và SHA-256 của JPEG gốc. Nhãn COCO do COCO Consortium cung cấp theo CC BY 4.0. Mẫu chỉ gồm ảnh CC BY hoặc CC BY-SA trong val2017. Phép tách loại trùng ID ảnh, chưa kiểm tra cảnh gần trùng. [Manifest 270 ảnh](data_manifest.csv) · [Điều khoản COCO](https://cocodataset.org/#termsofuse)

## Kiểm chứng và chạy lại

**Demo ngoại tuyến:** từ thư mục repo chạy `python src/audit_results.py`. Chỉ cần Python chuẩn. Lệnh dựng lại lựa chọn trên dev, thứ hạng từ dự đoán, hai danh sách theo seed, phép ghép khung, 40 lượt trong CSV chính và xác suất đối chứng. Kết quả cuối phải có `24/200`, `baseline: 4` và `proposed: 12`.

**Chạy từ ảnh gốc:** dùng Python 3.13, cài `python -m pip install -r requirements.txt`, đặt model vào `models/yolox_s.onnx`. Chạy `bash run_all.sh` tại thư mục repo. Bước chuẩn bị cần mạng để tải COCO. Script chạy thí điểm, dev và holdout, kiểm tra danh sách khóa trước khi chấm và đối chiếu khung đã lưu với tệp nhãn COCO. Có thể dựng lại các hình bằng `python src/render_examples.py`. [Model YOLOX-S ONNX](https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.onnx) · [Các lệnh theo thứ tự](run_all.sh)

## Đóng góp và phân công nhóm 03210

Nhóm đã xác nhận các phần việc ở cột thứ hai trong lần làm bài trước. Với lần đánh giá 200 ảnh, mỗi người phụ trách một phần kiểm tra, một minh chứng và khoảng hai phút trình bày.

| Thành viên | Công việc đã xác nhận | Phần kiểm tra và demo được giao cho lần bổ sung |
|---|---|---|
| Nguyễn Hữu Thịnh · 2A202603308 | Kiểm tra dữ liệu, nhãn và quyền sử dụng | **Dữ liệu.** Kiểm tra các tập 60/10/200 và điều kiện loại ID cũ. Đối chiếu nguồn, giấy phép và khung nhãn ảnh 207844. Trình bày cách tạo kho 200 ảnh và định nghĩa một ca lỗi. |
| Đinh Hữu Thái An · 2A202603283 | Quản lý pipeline, model và báo cáo | **Phương pháp.** Dựng lại hai danh sách top 5 trên dev, giải thích kết quả hòa và quy tắc B. Đối chiếu commit khóa danh sách. Dùng ca thí điểm 8844 để giải thích lý do thử B. |
| Nguyễn Nhật Minh · 2A202603210 | Kiểm tra đầu ra detector và minh chứng | **Đánh giá.** Chạy audit, đối chiếu 40 dòng CSV, tỷ lệ 12/20 và 4/20. Dùng ca 282298 để giải thích một lượt ưu tiên nhầm và ý nghĩa của đối chứng ngẫu nhiên. |

Ở lần bổ sung, Codex hỗ trợ viết và chạy mã, đối chiếu nhãn, tạo minh họa, tính thống kê và biên tập báo cáo.
