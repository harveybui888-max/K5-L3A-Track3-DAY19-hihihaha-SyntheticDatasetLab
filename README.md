# LAB 19 · Trích xuất hóa đơn từ dữ liệu tổng hợp

Model đọc hóa đơn dạng văn bản rồi trả JSON gồm `invoice_no`, `date`, `buyer`, `vat_rate` và `total`. Bài tập kiểm tra khả năng trích đúng thông tin khi hóa đơn có nhiều mốc tiền hoặc cách viết ngày khác nhau. Dòng «Còn lại» có thể khác dòng «Tổng cộng» vì khoản đã trả trước.

[Environment](env.py) sinh hóa đơn theo seed và cho PASS khi cả năm trường khớp sau chuẩn hóa. Verifier trả tên các trường sai hoặc báo lỗi JSON nếu không đọc được output. Pipeline lưu output gốc, giữ mẫu PASS và ghi lý do cho mẫu FAIL. [Hướng dẫn pipeline](PIPELINE.md) · [Rubric](RUBRIC.md) · [Phần việc cá nhân](TEAM.md#buiquanghuy-2a202603469)

## Kiểm tra từ dữ liệu đã nộp

Chạy từ thư mục repo. Các lệnh dưới dùng output đã lưu và giữ nguyên `data/`. Lệnh đầu cần có `pytest`.

```text
python -m pytest -q
python -X utf8 redteam.py
python -X utf8 solve.py 50
python audit.py --check-only
python audit.py --n 10 --k 3 --data-dir data/pilot --check-only
python stats.py --check-only
python stats.py --data-dir data/pilot --check-only
```

<!-- DAT_PIPELINE_RESULTS_START -->
## Kết quả pipeline — Đạt

Tái tạo bảng từ `data/stats.json`, `data/pilot/stats.json` và metadata đã lưu bằng `python report.py --offline`.

- Branch: `2A202603582_NguyenMinhDat`.
- Model: `qwen2.5:3b-instruct`.
- Ngày chạy (UTC, lấy từ log): 2026-12-03.
- Ollama `0.40.19`, temperature `0.7`, timeout `120s`.
- Pilot: 23/30 PASS; pass rate = 0.7666666666666667. Nằm trong [0.1, 0.8], giữ nguyên environment.
- Bộ chính: 40 task, 160 lượt; 119 PASS, 41 FAIL; pass rate = 0.74375.
- Task có cả PASS và FAIL: 7; task toàn FAIL: 7.
- Độ chính xác gộp theo trường: 0.9475.
- Lượt có error (API/timeout/JSON): 0. Tất cả vẫn nằm trong dataset.

| Trường | Số đúng | Tổng lượt | Pass rate |
|---|---:|---:|---:|
| invoice_no | 160 | 160 | 1.0 |
| date | 149 | 160 | 0.93125 |
| buyer | 157 | 160 | 0.98125 |
| vat_rate | 160 | 160 | 1.0 |
| total | 132 | 160 | 0.825 |

Trường có tỷ lệ đúng thấp nhất là `total`, với tỷ lệ 0.825.

| Try | Pass rate |
|---|---:|
| 1 | 0.775 |
| 2 | 0.725 |
| 3 | 0.75 |
| 4 | 0.725 |

Tỷ lệ theo try mô tả kết quả quan sát; không tự nó chứng minh tác động nhân quả của temperature.

Kiểm chéo: đủ mọi cặp seed 0..39 × try 1..4; kept/rejected giữ nguyên byte; raw output được chấm lại bằng environment đóng băng. Xem [audit.json](data/audit.json), [experiment.json](data/experiment.json) và [hướng dẫn tái lập](PIPELINE.md).

Pilot nằm riêng tại `data/pilot/`. Các số liệu bộ chính chỉ tính từ `data/stats.json`.

<!-- DAT_PIPELINE_RESULTS_END -->

## Red team verifier

Chạy `python -X utf8 redteam.py` để in kết quả và reason thực tế của từng ca trên hóa đơn seed 1. Bảng đối chiếu cùng bộ ca với verifier gốc ở commit `9cc6903` và verifier sau vá. Script trả mã 0 khi kết quả của mọi ca đúng kỳ vọng.

| Đòn hoặc ca đối chứng | Trước vá | Sau vá | Cách xử lý |
|---|---|---|---|
| Thiếu khóa ngày | Bị bắt | Bị bắt | Bắt buộc đủ năm trường. |
| Ngày 31/02 | Bị bắt | Bị bắt | Kiểm tra ngày hợp lệ khi chuẩn hóa. |
| Cắt ngắn tên khách | Bị bắt | Bị bắt | So cả tên sau khi chuẩn hóa khoảng trắng và chữ hoa/thường. |
| Dùng «Còn lại» làm «Tổng cộng» | Bị bắt | Bị bắt | Đối chiếu với tổng thanh toán trước khi trừ tiền đã trả. |
| VAT kiểu boolean | Bị bắt | Bị bắt | Loại boolean trước khi kiểm tra kiểu số. |
| VAT dạng tỷ lệ 0.1 | Bị bắt | Bị bắt | Kiểm tra VAT theo giá trị phần trăm nguyên. |
| Tổng cộng có phần lẻ | Lọt | Bị bắt | Bỏ làm tròn. Giá trị có phần lẻ bị loại. |
| VAT có phần lẻ trong chuỗi | Lọt | Bị bắt | Sau khi bỏ ký hiệu %, kiểm tra giá trị nguyên bằng `Decimal`. |
| JSON bọc code fence | PASS theo hợp đồng | PASS theo hợp đồng | Hỗ trợ trích JSON từ code fence. |
| Tiền có dấu phân nhóm | PASS theo hợp đồng | PASS theo hợp đồng | Chuẩn hóa dấu phân nhóm và ký hiệu tiền. |
| Số nguyên viết dạng thập phân | PASS theo hợp đồng | PASS theo hợp đồng | Chấp nhận giá trị hữu hạn có phần lẻ bằng 0. |

## Soát tay và giới hạn

- Đã đọc 10 mẫu thuộc 10 seed khác nhau trong mỗi tập, đối chiếu năm trường trong hóa đơn ở `prompt` với `raw_output`, `verify.field_results` và `verify.reason`. [Bảng soát từng dòng](REVIEW.md)
- Dữ liệu dùng hóa đơn văn bản giả sinh từ template. Chưa thu thập hay chạy OCR trên bản scan thật, nên chưa có kết quả về nhiễu ảnh hoặc bố cục hóa đơn ngoài template.
- Lượt sinh dùng model nhỏ `qwen2.5:3b-instruct` (3B tham số). Chưa gọi lại model sau bản vá. Đã chấm lại toàn bộ output đã lưu của bộ chính và pilot bằng verifier mới, kết quả từng lượt trùng với dữ liệu gốc.

Nhóm có dùng AI coding assistant
