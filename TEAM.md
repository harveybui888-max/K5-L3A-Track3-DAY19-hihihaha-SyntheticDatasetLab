# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng):
- Lớp: `L3A` / `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được):
- Task nhóm chọn:

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 |           |      |     |
|   2 |           |      |     |
|   3 | Bùi Quang Huy | 2A202603469 | Red team verifier, soát dataset và README |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## HoVaTen-MSSV

### Phần việc phụ trách

Phần 1 (environment, verifier) hay phần 2 (sinh, chấm, lọc), và file nào.

### Đóng góp cụ thể

Task làm gì và verifier kiểm điều kiện nào. Ca đã thử lừa: verifier chấm gì, vá thế nào nếu lách được. Nếu phụ trách dataset: sinh bao nhiêu, giữ bao nhiêu, vì sao loại. Nếu dùng AI coding assistant, ghi một dòng ở đây và trong README.

### Bằng chứng

Đường dẫn file hoặc mã commit. Một lệnh hoặc một lần chạy người khác tính lại được (số sinh, số giữ, số loại). Phần chưa chạy: ghi đúng tình trạng trong mục này và trong README.

## BuiQuangHuy-2A202603469

### Phần việc phụ trách

Chạy red team cho verifier, soát tay dataset của Đạt và trình bày kết quả trong README.

### Đóng góp cụ thể

Verifier ban đầu cho qua hai ca có phần lẻ do làm tròn tổng tiền và VAT. Sửa kiểm tra giá trị nguyên trong `env.py`. Sau vá cả tám đòn đều bị bắt, ba ca hợp lệ vẫn PASS. Đối chiếu 10 mẫu kept và 10 mẫu rejected, mỗi tập chọn từ 10 seed khác nhau. Reason khớp với nội dung ở cả 20 mẫu.

Nhóm có dùng AI coding assistant

### Bằng chứng

Bảng trước và sau vá, lệnh tái lập và số liệu sinh từ stats của Đạt có trong [README](README.md). Lý do giữ hoặc loại từng mẫu nằm trong [REVIEW.md](REVIEW.md). Đã chấm lại output lưu từ bộ chính và pilot, đồng thời kiểm tra lại toàn bộ số liệu bằng `python stats.py --check-only` cho từng tập. Chưa sinh lại bằng model sau bản vá và chưa thử trên bản scan hóa đơn thật.
