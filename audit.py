"""Recheck every record against the current environment and raw source bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import env
from generate import INSTRUCTION

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--n', type=int, default=40)
    p.add_argument('--k', type=int, default=4)
    p.add_argument('--data-dir', default='data')
    p.add_argument('--check-only', action='store_true', help='verify without modifying audit.json')
    a = p.parse_args()
    root = Path(a.data_dir)
    lines = (root/'runs.jsonl').read_bytes().splitlines(keepends=True)
    rows = [json.loads(line) for line in lines]
    assert len(rows) == a.n*a.k, 'unexpected number of runs'
    assert {(r['seed'],r['try']) for r in rows} == {(s,t) for s in range(a.n) for t in range(1,a.k+1)}, 'missing or duplicate run'
    for r in rows:
        task = env.reset(r['seed'])['task']
        assert r['model'] == 'qwen2.5:3b-instruct'
        assert r['prompt'] == task['doc_text']+INSTRUCTION, 'prompt changed or leaked ground_truth'
        assert r['fields_correct'] == r['verify']['fields_correct']
        if r['raw_output']:
            assert r['verify'] == env.verify(task,r['raw_output']), 'verifier result differs'
        else:
            assert r['error'] and not r['verify']['pass'], 'missing output without recorded error'
    for name, passed in [('kept.jsonl',True),('rejected.jsonl',False)]:
        assert (root/name).read_bytes() == b''.join(l for l,r in zip(lines,rows) if r['verify']['pass'] is passed), 'partition bytes differ'
    stats = json.loads((root/'stats.json').read_text(encoding='utf-8'))
    assert stats['runs']==len(rows)
    assert stats['passed']==sum(r['verify']['pass'] for r in rows)
    assert stats['passed']+stats['failed']==len(rows)
    result = {'ok':True,'expected_runs':a.n*a.k,'actual_runs':len(rows),
              'env_sha256':hashlib.sha256(Path(env.__file__).read_bytes()).hexdigest(),
              'runs_sha256':hashlib.sha256((root/'runs.jsonl').read_bytes()).hexdigest(),
              'partition_preserves_bytes':True,'all_raw_outputs_reverified':True}
    if not a.check_only:
        (root/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
