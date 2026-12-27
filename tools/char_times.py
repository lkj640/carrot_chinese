"""음성에서 글자마다 읽기 시작하는 시각을 뽑아 tools/<날짜>/times.json 으로 저장해요 (지금 읽는 글자 색칠용).

사용법:  python3 tools/char_times.py tools/2026-12-28 words.json
  words.json = faster-whisper word_timestamps 결과 [[시작, 끝, "글자들"], ...]
  대본 글자와 음성 인식 글자를 맞춰 보고, 안 맞는 글자는 앞뒤 글자 사이를 고르게 나눠요.
결과는 줄마다 [글자1 시각, 글자2 시각, ..., 마지막 글자 끝]. 한자만 세요.
"""
import difflib, json, os, re, sys
from pypinyin import lazy_pinyin

HAN = re.compile(r"[㐀-鿿豈-﫿]")
src, words = sys.argv[1:3]
sys.path.insert(0, src)
from lines import L, END
L = [l for l in L if l[0] != "H"]
W = []
for a, b, w in json.load(open(words)):
    h = HAN.findall(w)
    for i, c in enumerate(h): W.append((a + (b - a) * i / len(h), a + (b - a) * (i + 1) / len(h), c))
py = lambda cs: lazy_pinyin("".join(cs))
WP = [lazy_pinyin(w[2])[0] for w in W]
out, hit, tot = [], 0, 0
for i, l in enumerate(L):
    st, nx = l[1], (L[i + 1][1] if i + 1 < len(L) else END)
    zh = HAN.findall(l[2]); n = len(zh); t = [None] * n; e = [None] * n
    J = [j for j, w in enumerate(W) if st - 0.6 <= w[0] < nx + 0.3]
    sm = difflib.SequenceMatcher(None, [lazy_pinyin(c)[0] for c in zh], [WP[j] for j in J], autojunk=False)
    for a, b, k in sm.get_matching_blocks():
        for d in range(k): t[a + d], e[a + d] = W[J[b + d]][:2]
    ok = sum(x is not None for x in t); hit += ok; tot += n
    est_end = min(nx - 0.1, st + 0.35 + n * 0.3)
    end = min(nx, e[-1]) if n and e[-1] else est_end
    if t and t[0] is None: t[0] = st
    k = 0
    while k < n:  # 빈칸은 앞뒤 사이를 고르게
        if t[k] is None:
            m = k
            while m < n and t[m] is None: m += 1
            hi = t[m] if m < n else max(end, t[k - 1] + 0.12 * (m - k + 1))
            for q in range(k, m): t[q] = t[k - 1] + (hi - t[k - 1]) * (q - k + 1) / (m - k + 1)
            k = m
        else: k += 1
    p = st - 0.1; r = []
    for x in t + [max(end, t[-1] + 0.12)] if n else []:  # 순서와 범위 지키기
        p = max(p, min(x, nx)); r.append(round(p, 2))
    out.append(r)
json.dump(out, open(os.path.join(src, "times.json"), "w"), separators=(",", ":"))
print(f"{src}: {hit}/{tot}자 음성과 일치 ({hit / tot:.0%})")
