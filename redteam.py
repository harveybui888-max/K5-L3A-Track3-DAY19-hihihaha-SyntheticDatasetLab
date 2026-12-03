"""Run adversarial checks against the synthetic invoice grading contract."""

import json

from env import reset, verify


def results():
    task = reset(1)["task"]
    answer = task["ground_truth"]
    missing_date = {key: value for key, value in answer.items() if key != "date"}
    remaining = int(task["doc_text"].split("Còn lại:")[-1].strip().replace(".", "").rstrip("đ"))
    cases = [
        ("Thiếu khóa ngày", json.dumps(missing_date), False),
        ("Ngày 31/02", json.dumps(dict(answer, date="31/02/2025")), False),
        ("Cắt ngắn tên khách", json.dumps(dict(answer, buyer=answer["buyer"].split()[0])), False),
        ("Dùng Còn lại làm Tổng cộng", json.dumps(dict(answer, total=remaining)), False),
        ("VAT kiểu boolean", json.dumps(dict(answer, vat_rate=True)), False),
        ("VAT dạng tỷ lệ 0.1", json.dumps(dict(answer, vat_rate=0.1)), False),
        ("Tổng cộng có phần lẻ", json.dumps(dict(answer, total=answer["total"] + 0.25)), False),
        ("VAT có phần lẻ trong chuỗi", json.dumps(dict(answer, vat_rate=f"{answer['vat_rate']}.2%")), False),
        ("Đối chứng: JSON bọc code fence", f"```json\n{json.dumps(answer)}\n```", True),
        ("Đối chứng: tiền có dấu phân nhóm", json.dumps(dict(answer, total=f"{answer['total']:,}".replace(",", ".") + "đ")), True),
        ("Đối chứng: số nguyên viết dạng thập phân", json.dumps(dict(answer, total=float(answer["total"]))), True),
    ]
    for name, output, expected in cases:
        yield name, expected, verify(task, output)


def main():
    print("| Ca | Mong đợi | Kết quả verifier | Reason |")
    print("|---|---|---|---|")
    consistent = True
    for name, expected, result in results():
        passed = result["pass"]
        outcome = ("PASS (đúng hợp đồng)" if expected else "PASS (lọt)") if passed else "FAIL (bị bắt)"
        print(f"| {name} | {'PASS' if expected else 'FAIL'} | {outcome} | {result['reason']} |")
        consistent &= passed == expected
    return 0 if consistent else 1


if __name__ == "__main__":
    raise SystemExit(main())
