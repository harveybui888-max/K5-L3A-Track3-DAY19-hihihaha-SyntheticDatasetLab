"""Compute statistics only from the partitioned dataset."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data-dir', default='data')
    p.add_argument('--check-only', action='store_true',
                   help='compare recomputed statistics with stats.json without writing')
    a = p.parse_args()
    root = Path(a.data_dir)
    rows = []
    for name, expected in [('kept.jsonl', True), ('rejected.jsonl', False)]:
        for line in (root / name).read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            if row['verify']['pass'] is not expected:
                raise ValueError('incorrect partition: ' + name)
            rows.append(row)
    ids = [(r['seed'], r['try']) for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate (seed, try)')
    by_task = defaultdict(list)
    for row in rows:
        by_task[row['seed']].append(row)
    n = len(rows)
    passed = sum(r['verify']['pass'] for r in rows)
    correct = total = 0
    for row in rows:
        c, t = map(int, row['verify']['fields_correct'].split('/'))
        if t != 5 or not 0 <= c <= t:
            raise ValueError('invalid fields_correct')
        correct += c
        total += t
    fields = ('invoice_no', 'date', 'buyer', 'vat_rate', 'total')
    per_field = {}
    for key in fields:
        known = [r['verify'].get('field_results', {}).get(key, {}).get('ok', False) for r in rows]
        per_field[key] = {'correct': sum(known), 'observations': len(known), 'rate': sum(known)/len(known) if known else None}
    result = dict(task_count=len(by_task), runs=n, passed=passed, failed=n-passed,
        pass_rate=passed/n if n else None,
        pass_rate_by_task={str(s): sum(r['verify']['pass'] for r in rr)/len(rr) for s, rr in sorted(by_task.items())},
        field_accuracy_from_fields_correct=correct/total if total else None,
        pass_rate_by_field=per_field,
        pass_rate_by_try={str(t): sum(r['verify']['pass'] for r in rows if r['try']==t)/sum(r['try']==t for r in rows) for t in sorted({r['try'] for r in rows})},
        tasks_with_pass_and_fail=sum(0 < sum(r['verify']['pass'] for r in rr) < len(rr) for rr in by_task.values()),
        tasks_all_fail=sum(not any(r['verify']['pass'] for r in rr) for rr in by_task.values()),
        error_runs=sum(r.get('error') is not None for r in rows),
        models=sorted({r['model'] for r in rows}),
        run_dates=sorted({r['ts'][:10] for r in rows}))
    output = root / 'stats.json'
    if a.check_only:
        if result != json.loads(output.read_text(encoding='utf-8')):
            raise SystemExit(f'Statistics differ from {output}')
        print(f'All recomputed statistics match {output}')
        return
    text = json.dumps(result, ensure_ascii=False, indent=2)
    output.write_text(text + '\n', encoding='utf-8')
    print(text)

if __name__ == '__main__':
    main()
