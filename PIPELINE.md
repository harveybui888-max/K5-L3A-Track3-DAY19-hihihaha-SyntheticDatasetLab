# Phần việc Đạt — pipeline và thống kê

Branch: `2A202603582_NguyenMinhDat`. Model: `qwen2.5:3b-instruct`.
Environment lấy từ commit `94870b4`, giữ nguyên `env.py`.

Yêu cầu: Python 3.10+ (chỉ dùng thư viện chuẩn), Ollama đang chạy tại
`http://localhost:11434`, model đã tải bằng `ollama pull qwen2.5:3b-instruct`.
Generator gọi giao thức OpenAI-compatible `/v1/chat/completions` với temperature
0.7 và timeout 120 giây. Không cần cài OpenAI SDK.

Kiểm tra environment và chạy pilot riêng:

```powershell
python solve.py 20
python generate.py --n 10 --k 3 --output data/pilot/runs.jsonl
python filter.py --input data/pilot/runs.jsonl --out-dir data/pilot
python stats.py --data-dir data/pilot
```

Nếu pilot >0.8 hoặc <0.1, báo người 1; không tự sửa environment. Khi pilot được
chấp nhận, chạy bộ chính:

```powershell
python generate.py --n 40 --k 4
python filter.py
python stats.py
python audit.py --n 40 --k 4
python report.py
```

Generator tạo file mới, từ chối ghi đè file đã có để tránh trộn thí nghiệm.
Mỗi lượt được flush ngay, gồm cả lỗi. Prompt chỉ chứa `doc_text` và hướng dẫn cố
định; `raw_output` truyền nguyên văn vào verifier. Ground truth chỉ xuất hiện
trong kết quả chấm `verify.field_results`, sau khi gọi model.

`filter.py` giữ nguyên byte từng dòng. `stats.py` tính từ kept/rejected; trường
không có kết quả do lỗi API/JSON được tính là sai trong mẫu số tất cả lượt.
`audit.py` kiểm tra đủ mọi cặp seed/try, prompt, chấm lại raw output, đối chiếu
byte và tổng số. Ngày chạy thực tế nằm ở `ts` từng dòng và `run_dates` trong
`stats.json`; không ghi ngày dùng model trước khi có lượt thật.

Số liệu README phải lấy từ `data/stats.json`, không chỉnh tay. Pilot lưu riêng,
không cộng vào 160 lượt chính. Dữ liệu giả lập kiểm tra code nằm ngoài repo và
không được dùng làm dataset nộp.

Người 3: dùng `data/kept.jsonl` và `data/rejected.jsonl` để soát 10 mẫu mỗi loại
(nếu một loại ít hơn 10 mẫu thì báo đúng số có sẵn). Đối chiếu `doc_text`,
`raw_output`, `verify.reason`, `verify.field_results`; chạy lại `python audit.py`.
