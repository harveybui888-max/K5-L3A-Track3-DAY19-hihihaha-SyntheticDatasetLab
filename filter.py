"""Partition records without rewriting their bytes."""
import argparse
import json
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--input', default='data/runs.jsonl')
    p.add_argument('--out-dir', default='data')
    a = p.parse_args()
    source = Path(a.input)
    records = source.read_bytes().splitlines(keepends=True)
    # Validate before replacing output files.
    decisions = [json.loads(line)['verify']['pass'] for line in records]
    if any(type(v) is not bool for v in decisions):
        raise ValueError('verify.pass must be boolean')
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    if source.resolve() in {(out / name).resolve() for name in ('kept.jsonl', 'rejected.jsonl')}:
        raise ValueError('input cannot be an output file')
    with (out / 'kept.jsonl').open('wb') as kept, (out / 'rejected.jsonl').open('wb') as rejected:
        for line, passed in zip(records, decisions):
            (kept if passed else rejected).write(line)
    print(json.dumps({'runs': len(records), 'pass': sum(decisions), 'fail': len(records)-sum(decisions)}))

if __name__ == '__main__':
    main()
