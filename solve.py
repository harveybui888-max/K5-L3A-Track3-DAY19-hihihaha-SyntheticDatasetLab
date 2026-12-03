"""Lời giải tham chiếu cho env.py.

Ý nghĩa: nếu chính đáp án chuẩn mà verify() chấm FAIL thì verifier đang có bug —
phải sửa verifier trước khi tin bất kỳ con số nào.

Chạy:
    python solve.py        # 20 seed đầu
    python solve.py 50     # 50 seed đầu

Exit code 0 khi tất cả PASS, 1 nếu có FAIL (tiện để ghim vào CI/kiểm nhanh).
"""

import json
import sys

import env


def reference_output(task) -> str:
    """Đáp án chuẩn ở đúng định dạng một model hoàn hảo phải trả."""
    return json.dumps(task["ground_truth"], ensure_ascii=False)


def main(n_seeds: int = 20) -> int:
    fails = 0
    for seed in range(n_seeds):
        r = env.reset(seed)
        v = env.verify(r["task"], reference_output(r["task"]))
        if not v["pass"]:
            fails += 1
            print(f"seed {seed:03d}  FAIL  {v['fields_correct']}  {v['reason']}")
    print(f"--- {n_seeds - fails}/{n_seeds} PASS (lời giải tham chiếu qua verifier)")
    return 1 if fails else 0


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    sys.exit(main(n))
