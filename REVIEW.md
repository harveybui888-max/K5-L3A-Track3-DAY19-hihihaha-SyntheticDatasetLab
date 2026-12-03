# Soát tay kept và rejected

Nguồn là commit `9cc6903` của nhánh `2A202603582_NguyenMinhDat`. Duyệt từng file theo thứ tự lưu, lấy lượt đầu tiên của mỗi seed cho đến khi đủ 10 seed trong mỗi tập. Mỗi dòng là một lượt chạy được xác định bằng cặp seed và try. Đối chiếu số hóa đơn, ngày, tên khách, phần trăm VAT và tổng thanh toán trong phần hóa đơn của `prompt` với `raw_output`. Sau đó so lại với `verify.field_results` và `verify.reason`. Lý do chấm khớp với 20 lượt đã soát. Cách chọn này phủ nhiều hóa đơn hơn và là kiểm tra định tính.

## Kept

Mỗi mẫu dưới đây khớp đủ năm trường, với reason `all 5 fields match`. [Dữ liệu kept](data/kept.jsonl)

| Dòng | Seed | Try | Số hóa đơn | Ngày trên hóa đơn → output | Khách | VAT | Tổng (VND) |
|---:|---:|---:|---|---|---|---:|---:|
| 1 | 0 | 1 | HD-2510-3579 | 05/05/2025 → 2025-05-05 | Nguyễn Thị Lan | 10 | 54693100 |
| 5 | 2 | 1 | HD-2601-9523 | 21.07.2025 → 2025-07-21 | Trần Văn Đức | 8 | 50643360 |
| 9 | 3 | 1 | HD-2410-0216 | 18-05-26 → 2026-05-18 | Nguyễn Đức Thắng | 8 | 32350320 |
| 13 | 4 | 1 | HD-2509-4742 | 2025-04-17 → 2025-04-17 | Trần Văn Đức | 8 | 6897960 |
| 17 | 5 | 1 | HD-2508-4040 | 04-09-26 → 2026-09-04 | Lý Quốc Cường | 10 | 558800 |
| 21 | 6 | 1 | HD-2501-4468 | 24.04.2026 → 2026-04-24 | Võ Minh Tuấn | 10 | 74135600 |
| 25 | 7 | 1 | HD-2409-3518 | 14.02.2025 → 2025-02-14 | Hoàng Trung Kiên | 10 | 2890800 |
| 29 | 8 | 1 | HD-2604-6566 | 16.08.2025 → 2025-08-16 | Hoàng Trung Kiên | 10 | 38969700 |
| 33 | 9 | 1 | HD-2510-1325 | 20/09/2026 → 2026-09-20 | Đặng Thị Mai Anh | 8 | 25009560 |
| 34 | 10 | 1 | HD-2409-8030 | 2026-02-08 → 2026-02-08 | Bùi Thanh Hà | 10 | 6677000 |

## Rejected

Các trường ngoài reason đều khớp sau chuẩn hóa. [Dữ liệu rejected](data/rejected.jsonl)

| Dòng | Seed | Try | Reason | Đối chiếu hóa đơn → output |
|---:|---:|---:|---|---|
| 1 | 1 | 1 | sai trường: total | 27706800 → 27506800 (Còn lại) |
| 5 | 9 | 2 | sai trường: buyer | Đặng Thị Mai Anh → Đặng Thị Mai |
| 8 | 10 | 4 | sai trường: total | 6677000 → 6177000 (Còn lại) |
| 9 | 11 | 1 | sai trường: total | 7631800 → 7131800 (Còn lại) |
| 13 | 12 | 1 | sai trường: date | 01-09-25 (2025-09-01) → 25-09-2025 |
| 17 | 13 | 1 | sai trường: total | 33771100 → 33571100 (Còn lại) |
| 21 | 17 | 1 | sai trường: total | 46786680 → 46486680 (Còn lại) |
| 22 | 21 | 2 | sai trường: total | 33752160 → 33452160 (Còn lại) |
| 24 | 22 | 1 | sai trường: total | 7605400 → 7305400 (Còn lại) |
| 28 | 25 | 1 | sai trường: total | 55774400 → 55274400 (Còn lại) |
