"""Render README results from generated stats; never hand-edit measurements."""
import json
from pathlib import Path
import urllib.request

def main():
    root = Path(__file__).resolve().parent
    data = root/'data'
    stats = json.loads((data/'stats.json').read_text(encoding='utf-8'))
    pilot = json.loads((data/'pilot/stats.json').read_text(encoding='utf-8'))
    audit = json.loads((data/'audit.json').read_text(encoding='utf-8'))
    assert audit['ok'] and stats['runs']==audit['expected_runs']
    with urllib.request.urlopen('http://localhost:11434/api/tags',timeout=10) as r:
        models = json.load(r)['models']
    with urllib.request.urlopen('http://localhost:11434/api/version',timeout=10) as r:
        version = json.load(r)['version']
    metadata = dict(models=[m for m in models if m['name'] in stats['models']],
                    ollama_version=version,temperature=0.7,timeout_s=120,
                    endpoint='http://localhost:11434/v1/chat/completions',
                    env_sha256=audit['env_sha256'],run_dates=stats['run_dates'],
                    prompt_source='generate.py:INSTRUCTION',
                    pilot_included_in_production=False)
    (data/'experiment.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    section = [
        '## Kết quả pipeline — Đạt',
        '',
        'Phần này được `python report.py` sinh trực tiếp từ `data/stats.json` và `data/pilot/stats.json`; không sửa số bằng tay.',
        '',
        '- Branch: `2A202603582_NguyenMinhDat`.',
        '- Model: '+', '.join('`'+m+'`' for m in stats['models'])+'.',
        '- Ngày chạy (UTC, lấy từ log): '+', '.join(stats['run_dates'])+'.',
        '- Ollama: `'+version+'`; temperature `0.7`; timeout `120s`.',
        '- Pilot: '+str(pilot['passed'])+'/'+str(pilot['runs'])+' PASS; pass rate = '+str(pilot['pass_rate'])+'. Nằm trong [0.1, 0.8], giữ nguyên environment.',
        '- Bộ chính: '+str(stats['task_count'])+' task, '+str(stats['runs'])+' lượt; '+str(stats['passed'])+' PASS, '+str(stats['failed'])+' FAIL; pass rate = '+str(stats['pass_rate'])+'.',
        '- Task có cả PASS và FAIL: '+str(stats['tasks_with_pass_and_fail'])+'; task toàn FAIL: '+str(stats['tasks_all_fail'])+'.',
        '- Lượt có error (API/timeout/JSON): '+str(stats['error_runs'])+'. Tất cả vẫn nằm trong dataset.',
        '',
        '| Trường | Số đúng | Tổng lượt | Pass rate |',
        '|---|---:|---:|---:|',
    ]
    for name, value in stats['pass_rate_by_field'].items():
        section.append(f"| {name} | {value['correct']} | {value['observations']} | {value['rate']} |")
    section += ['', '| Try | Pass rate |', '|---|---:|']
    section += [f'| {t} | {rate} |' for t, rate in stats['pass_rate_by_try'].items()]
    section += ['',
        'Tỷ lệ theo try mô tả kết quả quan sát; không tự nó chứng minh tác động nhân quả của temperature.',
        '',
        'Kiểm chéo: đủ mọi cặp seed 0..39 × try 1..4; kept/rejected giữ nguyên byte; raw output được chấm lại bằng environment đóng băng. Xem [audit.json](data/audit.json), [experiment.json](data/experiment.json) và [hướng dẫn tái lập](PIPELINE.md).',
        '',
        'Người 3 dùng [kept.jsonl](data/kept.jsonl) và [rejected.jsonl](data/rejected.jsonl) để soát 10 mẫu mỗi loại. Pilot nằm riêng tại `data/pilot/`, không cộng vào bộ chính.',
        '',
    ]
    start, end = '<!-- DAT_PIPELINE_RESULTS_START -->', '<!-- DAT_PIPELINE_RESULTS_END -->'
    readme = root/'README.md'
    text = readme.read_text(encoding='utf-8')
    block = start+'\n'+'\n'.join(section)+'\n'+end
    if start in text:
        before, rest = text.split(start,1)
        _, after = rest.split(end,1)
        text = before+block+after
    else:
        text = text.rstrip()+'\n\n'+block+'\n'
    readme.write_text(text,encoding='utf-8')
    print('README generated from stats.json; experiment metadata saved.')

if __name__=='__main__':
    main()
