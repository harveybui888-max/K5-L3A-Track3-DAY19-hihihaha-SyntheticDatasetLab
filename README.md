# LAB 19 · Dataset từ environment của bạn

**Dựng một environment nhỏ có verifier, rồi dùng nó để sinh và lọc một dataset của riêng bạn.**

Đề tài, công cụ, model, ngôn ngữ, cách làm: bạn chọn. Không có starter pack, không có bước bắt buộc.
Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

![Task, environment, model, verifier, dataset; thử lừa verifier trước](assets/lab19-loop.svg)

## Hai phần

1. **Environment.** Một chỗ để model làm việc, và code biết thế nào là đúng.
   Tự hỏi: code chấm được không? Model có lúc đúng lúc sai không? Lừa được verifier không?
2. **Dataset.** Cho model chạy trong đó nhiều lần, giữ những gì verifier chấp nhận.

![Nhiều lượt chạy qua verifier; giữ một phần, phần bị loại có lý do](assets/lab19-funnel.svg)

### Vì sao chọn độ khó ở giữa

Task mà model luôn đúng hoặc luôn sai cho cùng một kết quả ở mọi lượt, nên verifier không phân biệt được gì.
Hình dưới tính tỉ lệ task có cả PASS lẫn FAIL theo pass rate *p* và số lượt *k*: `1 − pᵏ − (1 − p)ᵏ`.

![Tỉ lệ task có cả PASS lẫn FAIL theo pass rate và số lượt](assets/lab19-passrate.svg)

## Nộp ba thứ, kể cả những gì không chạy

![Ba thứ cần nộp: code, dataset, README](assets/lab19-deliverables.svg)

Miễn phí, máy chấm được, đo trung thực. Không cộng điểm cho dataset lớn. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Guide tương tác

Mở [`guide/index.html`](guide/index.html) trong trình duyệt (chạy offline): định hướng hai phần, vài trang
"hiểu thêm" có tương tác, công cụ, cách nộp, **24 tài liệu đọc thêm** và hỏi đáp.

[![Guide tương tác LAB 19](assets/guide-preview.png)](guide/index.html)

<!-- DAT_PIPELINE_RESULTS_START -->
## Kết quả pipeline — Đạt

Phần này được `python report.py` sinh trực tiếp từ `data/stats.json` và `data/pilot/stats.json`; không sửa số bằng tay.

- Branch: `2A202603582_NguyenMinhDat`.
- Model: `qwen2.5:3b-instruct`.
- Ngày chạy (UTC, lấy từ log): 2026-12-03.
- Ollama: `0.40.19`; temperature `0.7`; timeout `120s`.
- Pilot: 23/30 PASS; pass rate = 0.7666666666666667. Nằm trong [0.1, 0.8], giữ nguyên environment.
- Bộ chính: 40 task, 160 lượt; 119 PASS, 41 FAIL; pass rate = 0.74375.
- Task có cả PASS và FAIL: 7; task toàn FAIL: 7.
- Lượt có error (API/timeout/JSON): 0. Tất cả vẫn nằm trong dataset.

| Trường | Số đúng | Tổng lượt | Pass rate |
|---|---:|---:|---:|
| invoice_no | 160 | 160 | 1.0 |
| date | 149 | 160 | 0.93125 |
| buyer | 157 | 160 | 0.98125 |
| vat_rate | 160 | 160 | 1.0 |
| total | 132 | 160 | 0.825 |

| Try | Pass rate |
|---|---:|
| 1 | 0.775 |
| 2 | 0.725 |
| 3 | 0.75 |
| 4 | 0.725 |

Tỷ lệ theo try mô tả kết quả quan sát; không tự nó chứng minh tác động nhân quả của temperature.

Kiểm chéo: đủ mọi cặp seed 0..39 × try 1..4; kept/rejected giữ nguyên byte; raw output được chấm lại bằng environment đóng băng. Xem [audit.json](data/audit.json), [experiment.json](data/experiment.json) và [hướng dẫn tái lập](PIPELINE.md).

Người 3 dùng [kept.jsonl](data/kept.jsonl) và [rejected.jsonl](data/rejected.jsonl) để soát 10 mẫu mỗi loại. Pilot nằm riêng tại `data/pilot/`, không cộng vào bộ chính.

<!-- DAT_PIPELINE_RESULTS_END -->
