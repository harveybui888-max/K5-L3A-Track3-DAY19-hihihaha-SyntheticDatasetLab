# Nhóm hihihaha · LAB 19

- **Lớp** L3A
- **Nơi nộp** Nhánh `main` của repo `K5-L3A-Track3-DAY19-hihihaha-SyntheticDatasetLab`.
- **Task** Trích xuất số hóa đơn, ngày, tên khách hàng, phần trăm VAT và tổng thanh toán từ hóa đơn văn bản giả sang JSON.

Nhóm có dùng AI coding assistant

## Thành viên

| STT | Họ và tên | MSSV | Phần việc | Nhánh |
|---:|---|---|---|---|
| 1 | Hoàng Bảo Nguyên | 2A202603384 | Environment, verifier gốc và lời giải tham chiếu | `2A202603384_HoangBaoNguyen` |
| 2 | Nguyễn Minh Đạt | 2A202603582 | Sinh, lọc, thống kê và kiểm tra dataset | `2A202603582_NguyenMinhDat` |
| 3 | Bùi Quang Huy | 2A202603469 | Red team, vá verifier, soát tay dataset và README | `2A202603469_BuiQuangHuy` |

## HoangBaoNguyen-2A202603384

**Phần việc và đóng góp.** Xây dựng environment sinh hóa đơn theo seed, xử lý một bước trích xuất và chấm PASS khi cả năm trường khớp sau chuẩn hóa. Verifier trả lý do và kết quả từng trường. Lời giải tham chiếu kiểm tra verifier chấp nhận đáp án chuẩn qua nhiều seed.

**Bằng chứng.** Commit `94870b4`. Chạy `python -X utf8 solve.py 50`. [Environment](env.py) · [Lời giải tham chiếu](solve.py)

## NguyenMinhDat-2A202603582

**Phần việc và đóng góp.** Chạy `qwen2.5:3b-instruct` qua Ollama trên pilot và bộ chính. Lưu output gốc cùng kết quả chấm, tách kept/rejected và tính thống kê từ hai tập. Ví dụ, verifier loại mẫu ở seed 1, try 1 vì model lấy «Còn lại» thay cho «Tổng cộng». README lấy số lượt sinh, giữ, loại và pass rate trực tiếp từ stats. [Kết quả pipeline](README.md#kết-quả-pipeline--đạt)

**Bằng chứng.** Commit `8bd4691` và `9cc6903`. Chạy `python stats.py --check-only` để đối chiếu số liệu và `python audit.py --check-only` để chấm lại output đã lưu. [Pipeline](PIPELINE.md) · [Stats bộ chính](data/stats.json)

## BuiQuangHuy-2A202603469

**Phần việc và đóng góp.** Chạy tám đòn red team và ba ca đối chứng. Verifier gốc cho qua hai ca có phần lẻ do làm tròn tổng tiền và VAT. Sau khi sửa kiểm tra giá trị nguyên, cả tám đòn đều bị bắt và ba ca đối chứng vẫn PASS. Soát tay 10 mẫu kept và 10 mẫu rejected, mỗi tập chọn từ 10 seed khác nhau. Lý do chấm khớp ở cả 20 mẫu. Tổng hợp số liệu, bảng trước và sau vá, cùng giới hạn trong README.

**Bằng chứng.** Commit `1789d19` và `5d6b91d`. Chạy `python -X utf8 redteam.py`, `python -m pytest -q` và `python report.py --offline`. [README](README.md) · [Bảng soát tay](REVIEW.md)

## Giới hạn chung

Dữ liệu là hóa đơn văn bản giả từ template. Nhóm chưa thử scan hóa đơn thật hoặc chạy OCR. Sau bản vá, nhóm đã chấm lại toàn bộ output đã lưu của bộ chính và pilot, kết quả từng lượt khớp với dữ liệu gốc. Chưa sinh lại bằng model sau bản vá.
