# Soát tay kept và rejected

Nguồn là commit `9cc6903` của nhánh `2A202603582_NguyenMinhDat`. Chọn 10 dòng đầu của từng file theo thứ tự lưu. Mỗi dòng là một lượt chạy được xác định bằng cặp seed và try. Đối chiếu số hóa đơn, ngày, tên khách, phần trăm VAT và tổng thanh toán trong phần hóa đơn của `prompt` với `raw_output`. Sau đó so lại với `verify.field_results` và `verify.reason`. Không thấy lý do chấm lệch ở 20 dòng đã soát.

## Kept

Mỗi mẫu dưới đây khớp đủ năm trường, với reason `all 5 fields match`. [Dữ liệu kept](data/kept.jsonl)

| Dòng | Seed | Try | Số hóa đơn | Ngày trên hóa đơn → output | Khách | VAT | Tổng (VND) |
|---:|---:|---:|---|---|---|---:|---:|
| 1 | 0 | 1 | HD-2510-3579 | 05/05/2025 → 2025-05-05 | Nguyễn Thị Lan | 10 | 54693100 |
| 2 | 0 | 2 | HD-2510-3579 | 05/05/2025 → 2025-05-05 | Nguyễn Thị Lan | 10 | 54693100 |
| 3 | 0 | 3 | HD-2510-3579 | 05/05/2025 → 2025-05-05 | Nguyễn Thị Lan | 10 | 54693100 |
| 4 | 0 | 4 | HD-2510-3579 | 05/05/2025 → 2025-05-05 | Nguyễn Thị Lan | 10 | 54693100 |
| 5 | 2 | 1 | HD-2601-9523 | 21.07.2025 → 2025-07-21 | Trần Văn Đức | 8 | 50643360 |
| 6 | 2 | 2 | HD-2601-9523 | 21.07.2025 → 2025-07-21 | Trần Văn Đức | 8 | 50643360 |
| 7 | 2 | 3 | HD-2601-9523 | 21.07.2025 → 2025-07-21 | Trần Văn Đức | 8 | 50643360 |
| 8 | 2 | 4 | HD-2601-9523 | 21.07.2025 → 2025-07-21 | Trần Văn Đức | 8 | 50643360 |
| 9 | 3 | 1 | HD-2410-0216 | 18-05-26 → 2026-05-18 | Nguyễn Đức Thắng | 8 | 32350320 |
| 10 | 3 | 2 | HD-2410-0216 | 18-05-26 → 2026-05-18 | Nguyễn Đức Thắng | 8 | 32350320 |

## Rejected

Các trường ngoài reason đều khớp sau chuẩn hóa. [Dữ liệu rejected](data/rejected.jsonl)

| Dòng | Seed | Try | Reason | Đối chiếu hóa đơn → output |
|---:|---:|---:|---|---|
| 1 | 1 | 1 | sai trường: total | 27706800 → 27506800 (Còn lại) |
| 2 | 1 | 2 | sai trường: total | 27706800 → 27506800 (Còn lại) |
| 3 | 1 | 3 | sai trường: total | 27706800 → 27506800 (Còn lại) |
| 4 | 1 | 4 | sai trường: total | 27706800 → 27506800 (Còn lại) |
| 5 | 9 | 2 | sai trường: buyer | Đặng Thị Mai Anh → Đặng Thị Mai |
| 6 | 9 | 3 | sai trường: buyer, total | Đặng Thị Mai Anh → Đặng Thị Mai, 25009560 → 23157000 (Cộng tiền hàng) |
| 7 | 9 | 4 | sai trường: buyer | Đặng Thị Mai Anh → Đặng Thị Maihông |
| 8 | 10 | 4 | sai trường: total | 6677000 → 6177000 (Còn lại) |
| 9 | 11 | 1 | sai trường: total | 7631800 → 7131800 (Còn lại) |
| 10 | 11 | 2 | sai trường: total | 7631800 → 7131800 (Còn lại) |
