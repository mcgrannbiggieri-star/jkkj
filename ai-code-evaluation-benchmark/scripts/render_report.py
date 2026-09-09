"""Render a metrics-backed SVG; optionally create a PNG preview with Pillow.

The evaluator and SVG rendering use the Python standard library. Pillow is
only needed when --png is supplied. Both formats use the same drawing calls.
"""
import argparse
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--png', action='store_true')
    args = parser.parse_args()
    metrics = json.loads((ROOT / 'results/metrics.json').read_text(encoding='utf-8'))
    tasks = json.loads((ROOT / 'data/tasks.json').read_text(encoding='utf-8'))
    width, height = 1600, 1580
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
           '<title id="title">Constructed code evaluation results</title>',
           '<desc id="desc">Per-candidate passing cases for 20 hand-specified tasks. These are constructed examples, not real model outputs.</desc>']
    canvas = draw = None
    if args.png:
        from PIL import Image, ImageDraw, ImageFont
        canvas = Image.new('RGB', (width, height), '#0c1525')
        draw = ImageDraw.Draw(canvas)
    def rect(x, y, w, h, color, radius=0):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>')
        if draw:
            draw.rounded_rectangle((x, y, x + w, y + h), radius=radius, fill=color)
    def text(x, y, label, size=20, color='#dde7f6', bold=False):
        svg.append(f'<text x="{x}" y="{y}" font-family="Segoe UI, DejaVu Sans, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(str(label))}</text>')
        if draw:
            font = None
            for name in (('C:/Windows/Fonts/seguisb.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf'), 'DejaVuSans.ttf'):
                try:
                    font = ImageFont.truetype(name, size)
                    break
                except OSError:
                    pass
            font = font or ImageFont.load_default(size=size)
            draw.text((x, y), str(label), font=font, fill=color, anchor='ls')
    rect(0, 0, width, height, '#0c1525')
    rect(52, 48, 6, 84, '#5ce0c0', 3)
    text(82, 70, 'INDEPENDENT PORTFOLIO  /  CREATED 2026-09-09', 18, '#5ce0c0', True)
    text(82, 116, 'Code evaluation, made inspectable.', 42, bold=True)
    text(82, 157, 'A small test-based evaluation pipeline with explicit edge cases and traceable outcomes.', 22, '#a3b4cf')
    cards = [('TASKS', metrics['task_count'], '6 cases per task'), ('CANDIDATES', metrics['candidate_count'], '2 constructed samples each'),
             ('CASE EVALUATIONS', metrics['evaluation_count'], 'one fresh process per case'), ('PASSING CASES', f"{metrics['passed']} / {metrics['evaluation_count']}", f"{metrics['pass_rate']:.0%} pooled case pass rate")]
    for i, (label, value, detail) in enumerate(cards):
        x = 64 + i * 370
        rect(x, 200, 350, 145, '#142239', 14)
        text(x + 22, 233, label, 15, '#99acc9', True)
        text(x + 22, 281, value, 38, bold=True)
        text(x + 22, 316, detail, 17, '#a3b4cf')
    text(64, 395, 'PASSING CASES BY TASK', 22, bold=True)
    rect(970, 380, 16, 16, '#5ce0c0', 3)
    text(995, 394, 'Reference', 18)
    rect(1160, 380, 16, 16, '#f5b869', 3)
    text(1185, 394, 'Constructed error', 18)
    text(64, 431, 'A/B order alternates. Preference follows test results only; all cases have equal weight.', 19, '#a3b4cf')
    text(64, 476, 'TASK / KNOWN DEFECT', 15, '#8199bc', True)
    text(620, 476, 'CANDIDATE A', 15, '#8199bc', True)
    text(1060, 476, 'CANDIDATE B', 15, '#8199bc', True)
    scores = {(r['task_id'], r['candidate_id']): r for r in metrics['candidates']}
    for i, task in enumerate(tasks):
        y = 493 + i * 43
        if i % 2 == 0:
            rect(54, y - 3, 1490, 42, '#101e32', 4)
        text(68, y + 16, task['title'], 18, bold=True)
        text(350, y + 16, task['error_label'].replace('_', ' '), 15, '#91a6c5')
        for j, candidate in enumerate(task['candidates']):
            score = scores[(task['id'], candidate['id'])]
            x = 620 + j * 440
            rect(x, y + 2, 305, 16, '#213149', 5)
            rect(x, y + 2, 305 * score['pass_rate'], 16, '#5ce0c0' if candidate['role'] == 'reference' else '#f5b869', 5)
            text(x + 323, y + 18, f"{score['passed']}/{score['total']}", 18)
    rect(64, 1380, 1470, 138, '#142239', 12)
    text(86, 1411, 'READ THIS RESULT CORRECTLY', 16, '#5ce0c0', True)
    text(86, 1443, 'Synthetic, intentionally constructed candidates. No captured model responses or model ranking.', 21)
    text(86, 1473, 'New AI-assisted work; no company or client affiliation, and no claim of historical work.', 19, '#a3b4cf')
    text(86, 1500, 'Source: results/metrics.json + data/tasks.json. Subprocess timeout is not a security sandbox.', 17, '#a3b4cf')
    text(64, 1553, 'REPRODUCIBLE  /  STANDARD-LIBRARY EVALUATOR  /  CASE-LEVEL JSON + CSV', 15, '#8199bc')
    svg.append('</svg>')
    (ROOT / 'results/overview.svg').write_text('\n'.join(svg) + '\n', encoding='utf-8')
    if canvas:
        canvas.save(ROOT / 'results/overview.png')
    print('Rendered results/overview.svg' + (' and results/overview.png' if canvas else ''))


if __name__ == '__main__':
    main()
