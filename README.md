# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

Tìm thêm ảnh chứa người nhỏ mà mô hình đã bỏ sót. So sánh cách tìm của nhóm với chọn ngẫu nhiên. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề A. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Trong `protocol.target_failure`, định nghĩa người nhỏ và thế nào là một ca bỏ sót. Nếu dùng mô hình phát hiện, ghi phiên bản, ngưỡng tin cậy và ngưỡng IoU (độ chồng giữa hai khung bao) dùng để xác minh.
- Chọn cùng `K` ảnh từ cùng kho ứng viên cho hai cách. Dùng chọn ngẫu nhiên làm đối chứng. Tách tập dùng để phát triển phương pháp khỏi kho ứng viên. Nếu giả lập kho chưa gán nhãn, chỉ mở nhãn sau khi đã chốt danh sách.
- Điền `evidence/selected.csv`. Đặt `method=baseline` cho chọn ngẫu nhiên và `method=proposed` cho cách của nhóm. Đánh `rank` từ 1 đến `K` riêng cho mỗi cách. `verified=true` khi ảnh có lỗi mục tiêu đã xác minh, `false` khi đã kiểm và ảnh không có lỗi đó.
- Báo tỷ lệ ảnh có lỗi mục tiêu cho từng cách và mức chênh theo điểm phần trăm. Nếu đối chứng bằng 0, chỉ báo chênh lệch. Minh họa ít nhất **3 ảnh** đúng hoặc sai bằng tư liệu được phép chia sẻ.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "A",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Lấy mẫu ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Tìm ảnh tương tự",
      "seed": null
    },
    "split_rule": "Tách tập dev khỏi kho ứng viên theo cảnh.",
    "verification_rule": "Đối chiếu nhãn gốc và dự đoán sau khi khóa danh sách. Ngưỡng tin cậy 0,30 và IoU 0,50.",
    "k": 2,
    "target_failure": "Ảnh có ít nhất một người cao dưới 32 px mà detector bỏ sót."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,img-02,false,README.md
baseline,2,img-03,false,README.md
proposed,1,img-01,true,README.md
proposed,2,img-02,false,README.md
```

Kết quả ví dụ: đối chứng 0/2, cách của nhóm 1/2, chênh lệch **+50 điểm phần trăm**.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

Phạm vi của bài là ảnh COCO có người rất nhỏ, trong đó detector có thể bỏ sót do kích thước vật thể và độ phân giải. Giả thuyết: ưu tiên các ảnh có tín hiệu người nhỏ và điểm tin cậy thấp sẽ tìm được nhiều ca bỏ sót hơn lấy mẫu ngẫu nhiên trong cùng kho ứng viên. Tham khảo mô tả COCO (Lin et al., *Microsoft COCO: Common Objects in Context*, ECCV 2014, https://arxiv.org/abs/1405.0312) và tài liệu đánh giá phát hiện vật thể theo IoU. Hiện chưa có file ảnh, nhãn và log detector trong repository nên phần kết quả vẫn để partial; không suy diễn hit-rate khi chưa xác minh.

### Dữ liệu và quyền sử dụng

Nguồn dự kiến là COCO 2017 validation vì có nhãn person và quy ước công khai để kiểm tra. Kho ứng viên và tập phát triển phải tách theo scene/source item; hiện chưa tải dữ liệu vào repo nên chưa có số cảnh hoặc số ảnh thật. Chỉ ghi `rights_status=allowed` và `share_allowed=yes` sau khi kiểm điều khoản COCO; mẫu chưa rõ quyền phải loại khỏi pool. Giới hạn hiện tại: chưa có detector, nhãn cục bộ, checksum hay bằng chứng ảnh để kiểm tra.

### Cài đặt và chạy lại

Detector dự kiến dùng YOLOX-S ONNX: https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.onnx. Khi có dữ liệu, cần ghi runtime/phiên bản ONNX Runtime, tiền xử lý ảnh, ngưỡng confidence 0,30, IoU 0,50 và lệnh chạy suy luận. Hiện chưa tải model hoặc ảnh vào repository, nên chưa thể tái chạy hay xác nhận kết quả.

### Đối chứng và kết quả

Thiết kế đối chứng đã cố định trong `submission.json`: baseline lấy ngẫu nhiên với seed 1601, proposed lọc tín hiệu người nhỏ/điểm tin cậy thấp, cùng pool và K=5. Pipeline nằm tại `src/run_yolox_coco.py`, lệnh chạy ở `run_all.sh`, bảng danh sách ở `evidence/selected.csv`. Hiện danh sách có placeholder `PENDING` vì COCO ảnh chưa được tải đủ và chưa chạy inference hoàn chỉnh; do đó chưa báo cáo tử số, mẫu số hoặc phần trăm chênh lệch giả. Sau khi chạy xong, thay từng placeholder bằng sample ID thật, đánh `verified` sau đối chiếu nhãn COCO và ghi công thức hit-rate vào đây.

### Phân tích lỗi và bước tiếp theo

[Mô tả ít nhất một ca sai hoặc một giới hạn của phương pháp. Nêu cách xử lý hoặc cách kiểm chứng tiếp.]

### Demo và đóng góp

Demo hiện tại: cài dependency, đặt model vào `models/yolox_s.onnx`, đặt COCO annotations/ảnh vào `data/`, rồi chạy `bash run_all.sh`. Các thư mục `src/`, `outputs/` và `evidence/` đã được tạo theo cấu trúc tái lập. Chưa ghi tên thành viên hoặc minh họa ảnh thật vì nhóm chưa cung cấp danh sách thành viên và dữ liệu chưa chạy xác minh; cần bổ sung trước khi chuyển `status` sang `completed`.
