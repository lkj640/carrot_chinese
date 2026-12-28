"""모임에서 쓰는 PDF: 단어(병음·중국어 풀이·한국어 뜻) + 병음을 얹은 대본 + 토론 질문.

사용법:  python3 tools/build_script_pdf.py 2026-12-28 [2027-01-04 ...]
  meetings.json과 meetings/<날짜>/data.json을 읽어 meetings/<날짜>/script.pdf를 만들어요.
"""
import datetime as dt, html, json, os, shutil, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from ruby import ruby
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
e = lambda s: html.escape(str(s), quote=False)
CSS = """
@page { size: A4; margin: 15mm 15mm 16mm; @bottom-center { content: counter(page) " / " counter(pages); font: 9pt "PingFang SC"; color: #8a6f5a; } }
* { box-sizing: border-box; } body { margin: 0; color: #1f1a17; font: 13.5pt/1.5 "PingFang SC", sans-serif; }
h1 { font: 900 24pt/1.3 "Songti SC", serif; color: #a81c1c; margin: 0 0 2mm; }
.top { border-top: 1.2mm solid #a81c1c; border-bottom: .3mm solid #c9973a; padding: 4mm 0 3mm; margin-bottom: 4mm; }
.meta { font-size: 11pt; color: #5b4a40; }
h2 { font: 900 17pt/1.4 "Songti SC", serif; color: #a81c1c; margin: 6mm 0 2mm; border-bottom: .4mm solid #c9973a; break-after: avoid; }
h3 { font: 700 13pt/1.4 "Songti SC", serif; color: #7a2a1c; margin: 5mm 0 1.5mm; break-after: avoid; }
ruby { ruby-align: center; } rt { font: 7.6pt/1.1 "Helvetica Neue", Arial, sans-serif; color: #7d5a4a; padding: 0 .35mm; }
.turn { position: relative; min-height: 13.2mm; padding: .6mm 0 .6mm 17mm; break-inside: avoid; } .keep { break-inside: avoid; }
.who { position: absolute; left: 0; top: .6mm; font-size: 11pt; font-weight: 600; padding-top: 3.6mm; line-height: 1.25; } .who small { display: block; font-weight: 400; font-size: 8pt; color: #8a7a70; }
.A .who { color: #a81c1c; } .B .who { color: #256455; }
.zh { line-height: 2.05; orphans: 2; widows: 2; } .latin { overflow-wrap: anywhere; }
.talk { break-before: page; } .q { break-inside: avoid; border: .35mm solid #c9973a; border-left: 1.6mm solid #a81c1c; border-radius: 2mm; padding: 1.8mm 4mm 2.5mm; margin: 0 0 2.6mm; }
.q .n { font-size: 10.5pt; font-weight: 600; color: #a81c1c; } .q .zh { font-size: 14.5pt; font-weight: 600; line-height: 1.95; } .q rt { font-weight: 400; font-size: 8pt; }
.hint { font-size: 10pt; color: #7a2a1c; margin-top: 1mm; } .hs { display: grid; grid-template-columns: 1fr 1fr; column-gap: 5mm; } .q .h { font-size: 11pt; font-weight: 400; line-height: 1.95; } .q .h rt { font-size: 7pt; }
.w { border-bottom: .2mm solid #b9aa9c; height: 8.5mm; }
.vg { display: grid; grid-template-columns: 1fr 1fr; column-gap: 6mm; } .text { break-before: page; }
.v { display: grid; grid-template-columns: 27mm 1fr; column-gap: 2.5mm; align-items: center; break-inside: avoid; border-bottom: .2mm solid #e3d6c8; padding: .8mm 0 1.2mm; }
.v .zh { font-size: 13pt; font-weight: 600; line-height: 1.9; } .v .py { font: 8pt/1.2 "Helvetica Neue", Arial, sans-serif; color: #7d5a4a; }
.v .d { font-size: 9.5pt; line-height: 1.35; } .v .ko { font: 8.5pt/1.35 "Apple SD Gothic Neo", sans-serif; color: #256455; }
"""
def zh(z, p, cls="zh"):
    return f'<div class="{cls}" lang="zh-CN">{ruby(z, p) or e(z)}</div>'

def build(date, site):
    m = next(x for x in site["meetings"] if x["date"] == date)
    d = json.load(open(f"{ROOT}/meetings/{date}/data.json", encoding="utf-8"))
    day = dt.date.fromisoformat(date)
    who_all = list(dict.fromkeys(n for s in d["sections"] for n in s["who"].values()))
    place = m.get("place") or site["defaults"]["place"]
    o = [f'<div class="top"><h1>{e(m["title"])}</h1><div class="meta">{e(m["label"])} · {day.year}年{day.month}月{day.day}日（周{"一二三四五六日"[day.weekday()]}）{e(m["time"])} · {e(place)}<br>'
         f'{e(m["channel"])} · {e(m["level"])} · {e(m["duration"])} · 主播：{e("、".join(who_all))}</div></div>']
    n = iter("一二三")
    if d.get("vocab"):
        o.append(f"<h2>{next(n)}、生词</h2>")
        for g in d["vocab"]:
            o.append(f'<h3>{e(g["title"])}</h3><div class="vg">')
            for r in g["rows"]:
                w, py, ko, df = r if len(r) > 3 else (r[0], "", r[1], "") if len(r) == 2 else (*r, "")
                word = ruby(w, py)
                word = f'<div class="zh" lang="zh-CN">{word}</div>' if word else f'<div><div class="zh" lang="zh-CN">{e(w)}</div><div class="py">{e(py)}</div></div>'
                o.append(f'<div class="v">{word}<div>' + (f'<div class="d" lang="zh-CN">{e(df)}</div>' if df else "") + f'<div class="ko" lang="ko">{e(ko)}</div></div></div>')
            o.append("</div>")
        o.append(f'<div class="text"><h2>{next(n)}、课文</h2></div>')
    else: o.append(f"<h2>{next(n)}、课文</h2>")
    for s in d["sections"]:
        head = f'<div class="keep"><h3>{e(s["title"])}</h3>'  # 소제목은 첫 대사와 붙여 둬요
        turns = []
        for l in s["lines"]:  # 같은 사람이 이어 말하면 한 문단으로
            if turns and turns[-1][0] == l["s"]: turns[-1][2].append(l)
            else: turns.append((l["s"], l["t"], [l]))
        for sp, t, ls in turns:
            body = "".join(ruby(l["es"], l["py"]) or f'<span class="latin">{e(l["es"])}</span>' for l in ls)
            o.append(head + f'<div class="turn {sp}"><div class="who">{e(s["who"].get(sp, sp))}<small>{int(t // 60)}:{int(t % 60):02d}</small></div><div class="zh" lang="zh-CN">{body}</div></div>' + ("</div>" if head else "")); head = ""
    o.append(f'<div class="talk"><h2>{next(n)}、讨论问题</h2>')
    for i, q in enumerate(d["discussion"]["topics"], 1):
        o.append(f'<div class="q"><div class="n">问题 {i}</div>{zh(q["zh"], q["py"])}<div class="hint">可以这样说：</div>'
                 + '<div class="hs">' + "".join(zh(h[0], h[1], "zh h") for h in q["hints"]) + '</div><div class="w"></div></div>')
    o.append("</div>")
    page = f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{e(m["title"])}</title><style>{CSS}</style><body>{"".join(o)}</body></html>'
    out = f"{ROOT}/meetings/{date}/script.pdf"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        f = os.path.join(td, "p.html"); open(f, "w", encoding="utf-8").write(page)
        tmp = os.path.join(td, "o.pdf")
        # 크롬이 PDF를 다 쓰고도 안 끝날 때가 있어서, 파일이 완성되면 직접 닫아요
        p = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer", f"--user-data-dir={td}/u", f"--print-to-pdf={tmp}", "file://" + f],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        done = lambda: os.path.exists(tmp) and open(tmp, "rb").read().rstrip().endswith(b"%%EOF")
        try:
            for _ in range(200):
                if done() or p.poll() is not None: break
                time.sleep(0.2)
            assert done(), "PDF가 만들어지지 않았어요"
        finally:
            p.terminate()
            try: p.wait(10)
            except subprocess.TimeoutExpired: p.kill(); p.wait()
        shutil.copyfile(tmp, out)
    print(out, os.path.getsize(out) // 1024, "KB")

if __name__ == "__main__":
    site = json.load(open(f"{ROOT}/meetings.json", encoding="utf-8"))
    for x in sys.argv[1:]: build(x, site)
