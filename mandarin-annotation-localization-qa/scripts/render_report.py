"""Render the checked metrics as SVG; --png also requires Pillow."""
import argparse
import csv
from html import escape
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--png', action='store_true')
    args = parser.parse_args()
    m = json.loads((ROOT/'reports/metrics.json').read_text(encoding='utf-8'))
    search = 'query_count' in m
    if search:
        title, subtitle = 'Chinese search relevance', 'Lexical baseline against constructed rubric judgments'
        cards = [('QUERIES',m['query_count']),('CANDIDATES',m['candidate_count']),('MACRO NDCG@3',f"{m['macro_ndcg_at_3']:.4f}")]
        with (ROOT/'reports/by_intent.csv').open(encoding='utf-8',newline='') as f:
            rows = [(r['intent'].title(),float(r['macro_ndcg_at_3'])) for r in csv.DictReader(f)]
        scale=1
        heading='Macro nDCG@3 by query intent (0 to 1)'
        note=f"Top result has best label: {m['top_best_count']}/{m['query_count']} queries. Lexical ties: {m['top_tie_queries']}."
    else:
        title, subtitle = 'Mandarin localization QA', 'Constructed examples, traceable corrections and narrow rules'
        cards = [('EXAMPLES',m['records']),('PROPOSED CORRECTIONS',m['flawed_records']),('INTENTS',len(m['intent_counts']))]
        rows=[('Clean original text',m['clean_records']),('Mechanically flagged',m['mechanically_flagged_records']),('Contextual issues only',m['subjective_only_records'])]
        scale=m['records']
        heading='Original records by review route (count)'
        note=f"Rule expectation mismatches: {m['rule_expectation_mismatches']}. Corrected-text rule hits: {m['corrected_text_rule_hits']}."
    width,height=1280,850
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title"><title id="title">{escape(title)}</title>']
    canvas=draw=None
    if args.png:
        from PIL import Image, ImageDraw, ImageFont
        canvas=Image.new('RGB',(width,height),'#f5f2ea'); draw=ImageDraw.Draw(canvas)
    def rect(x,y,w,h,color):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
        if draw: draw.rectangle((x,y,x+w,y+h),fill=color)
    def text(x,y,label,size=20,color='#102d43',bold=False):
        svg.append(f'<text x="{x}" y="{y}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(str(label))}</text>')
        if draw:
            font=None
            for path in [('C:/Windows/Fonts/seguisb.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf'),'DejaVuSans.ttf']:
                try: font=ImageFont.truetype(path,size); break
                except OSError: pass
            if font is None: font=ImageFont.load_default()
            draw.text((x,y),str(label),font=font,fill=color,anchor='ls')
    rect(0,0,width,height,'#f5f2ea'); rect(0,0,width,10,'#087f78')
    text(55,70,'INDEPENDENT EVALUATION / SEPTEMBER 2026',16,'#087f78',True)
    text(55,130,title,46,bold=True); text(55,175,subtitle,23,'#586e80')
    for i,(label,value) in enumerate(cards):
        x=55+i*400
        rect(x,220,370,140,'#fffef9')
        text(x+24,256,label,14,'#586e80',True); text(x+24,325,value,45,bold=True)
    text(55,420,heading,23,bold=True)
    for i,(label,value) in enumerate(rows):
        y=473+i*56
        text(55,y+23,label,18)
        rect(320,y,780,28,'#dce5e3'); rect(320,y,780*value/scale,28,'#087f78')
        text(1120,y+23,f'{value:.3f}' if search else str(value),19,bold=True)
    text(55,743,note,18)
    text(55,787,'Synthetic AI-assisted examples. No model accuracy or independent human agreement is claimed.',17,'#586e80')
    svg.append('</svg>')
    (ROOT/'reports/overview.svg').write_text('\n'.join(svg),encoding='utf-8')
    if canvas: canvas.save(ROOT/'reports/overview.png',optimize=True)
    print('Rendered overview from reports/metrics.json')
if __name__=='__main__': main()
