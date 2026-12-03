"""Run invoice extraction against an OpenAI-compatible local endpoint."""
import argparse
import importlib
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ('invoice_no', 'date', 'buyer', 'vat_rate', 'total')
INSTRUCTION = ('\n\nĐọc hóa đơn trên và trích xuất dữ liệu. Trả về CHÍNH XÁC MỘT JSON duy nhất, '
               'không thêm chữ nào khác, với đúng 5 khóa: invoice_no (chuỗi), date (YYYY-MM-DD), '
               'buyer (chuỗi), vat_rate (số 8 hoặc 10), total (số nguyên, đơn vị VND).')

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--n', type=int, default=30)
    p.add_argument('--k', type=int, default=4)
    p.add_argument('--model', default='qwen2.5:3b-instruct')
    p.add_argument('--start-seed', type=int, default=0)
    p.add_argument('--output', default='data/runs.jsonl')
    p.add_argument('--env-module', default='env')
    p.add_argument('--base-url', default='http://localhost:11434/v1')
    p.add_argument('--timeout', type=float, default=120)
    a = p.parse_args()
    if a.n < 1 or a.k < 1:
        p.error('n and k must be positive')
    env = importlib.import_module(a.env_module)
    if a.env_module != 'env':
        p.error('Production generator requires the real env module')
    path = Path(a.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation prevents accidentally mixing different experiments.
    completed = passed = 0
    with path.open('x', encoding='utf-8') as f:
        for seed in range(a.start_seed, a.start_seed + a.n):
            for attempt in range(1, a.k + 1):
                started = time.perf_counter()
                row = dict(seed=seed, try_=attempt, model=a.model, prompt='', raw_output='',
                           verify={'pass': False, 'reason': 'not_run', 'fields_correct': '0/5'},
                           latency_s=0, error=None, ts=datetime.now(timezone.utc).isoformat())
                row['try'] = row.pop('try_')
                try:
                    task = env.reset(seed)['task']
                    row['prompt'] = task['doc_text'] + INSTRUCTION
                    payload = json.dumps(dict(model=a.model, temperature=0.7,
                        messages=[{'role': 'user', 'content': row['prompt']}])).encode('utf-8')
                    req = urllib.request.Request(a.base_url.rstrip('/') + '/chat/completions', data=payload,
                        headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ollama'})
                    with urllib.request.urlopen(req, timeout=a.timeout) as response:
                        result = json.load(response)
                    row['raw_output'] = result['choices'][0]['message']['content']
                    if not isinstance(row['raw_output'], str):
                        raise ValueError('API content is not a string')
                    row['verify'] = env.verify(task, row['raw_output'])
                    if row['verify']['reason'].startswith('json_error'):
                        row['error'] = row['verify']['reason']
                    if row['verify'].get('pass') and row['verify'].get('fields_correct') != '5/5':
                        raise ValueError('verifier contract violation: PASS requires 5/5')
                except Exception as exc:
                    row['error'] = type(exc).__name__ + ': ' + str(exc)
                    row['verify'] = {'pass': False, 'reason': row['error'], 'fields_correct': '0/5', 'field_results': {}}
                row['fields_correct'] = row['verify']['fields_correct']
                row['latency_s'] = round(time.perf_counter() - started, 6)
                f.write(json.dumps(row, ensure_ascii=False) + '\n')
                f.flush()
                completed += 1
                passed += row['verify']['pass']
                if completed % 5 == 0 or completed == a.n * a.k:
                    print(f"{completed}/{a.n*a.k} pass_rate={passed/completed} errors_last={row['error']}", flush=True)

if __name__ == '__main__':
    main()
