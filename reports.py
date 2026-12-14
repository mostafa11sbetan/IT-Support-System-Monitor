"""Export only aggregate diagnostic data; never collect usernames or IP addresses."""
import html
import json
from pathlib import Path


def export_report(path, metrics, network, findings):
    path = Path(path)
    payload = {'metrics': metrics, 'network': network, 'findings': findings}
    if path.suffix.lower() == '.json':
        path.write_text(json.dumps(payload, indent=2), encoding='utf-8')
    elif path.suffix.lower() == '.html':
        esc = lambda value: html.escape(str(value))
        rows = ''.join(f'<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>' for k,v in metrics.items())
        checks = ''.join(f'<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>' for k,v in (network or {}).items())
        items = ''.join(f'<li><b>{esc(f["level"])} — {esc(f["area"])}</b>: {esc(f["message"])}<br>{esc(f["action"])}</li>' for f in findings)
        path.write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>IT Health Report</title><style>body{{font:16px system-ui;max-width:900px;margin:40px auto;padding:0 20px;color:#162439}}table{{border-collapse:collapse;width:100%}}th,td{{padding:9px;text-align:left;border-bottom:1px solid #ddd}}li{{margin:14px 0}}h1,h2{{color:#145d8b}}</style><h1>IT Health Report</h1><p>Read-only diagnostic snapshot. Review before sharing.</p><h2>System metrics</h2><table>{rows}</table><h2>Network checks</h2><table>{checks or '<tr><td>Not run</td></tr>'}</table><h2>Findings &amp; recommendations</h2><ul>{items}</ul><p>Heuristic findings are not definitive diagnoses.</p></html>''', encoding='utf-8')
    else:
        raise ValueError('Choose a .json or .html filename.')
