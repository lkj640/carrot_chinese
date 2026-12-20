"""시즌 2 · 1주차(12/28) 토론 교재(workbook.html) 만들기 → Chrome으로 PDF 출력.
python3 tools/2026-12-28/build_book.py tools/2026-12-28 meetings/2026-12-28/workbook.html
토론 모임용 구성: 진행 순서 → 몸풀기 → 토론 표현 → 구간별 대본 + 내용 확인 → 핵심 문형 → 토론 → 복습 퀴즈 → 부록
새로 쓴 중국어 문장의 병음은 tools/autopy.py가 자동으로 달아요(눈으로 확인할 것).
"""
import sys, html
work, out = sys.argv[1:3]
sys.path.insert(0, work)
from lines import L, END
from vocab import VOCAB
sys.path.insert(0, f"{work}/..")
from ruby import zp
from autopy import py as AP

e = lambda s: html.escape(s, quote=False)
fmt = lambda t: f"{int(t)//60}:{int(t)%60:02d}"
PYS = {x[2]: x[3] for x in L if x[0] != "H"}  # 대본에 있는 문장은 대본 병음 그대로


def R(z, tag="span"):
    """한자 위에 병음"""
    return zp(z, PYS.get(z) or AP(z), tag)


D = []
for x in L:
    if x[0] == "H": D.append({"title": x[1], "who": x[2], "lines": []})
    else: D[-1]["lines"].append(x)
dstart = lambda i: D[i]["lines"][0][1]
dend = lambda i: D[i + 1]["lines"][0][1] if i + 1 < len(D) else END


def h(tag, title): return f'<h2><span class="tag">{tag}</span>{title}</h2>'
def box(title, body, cls="y"): return f'<div class="box {cls}"><b>{title}</b>{body}</div>'
def ol(items): return '<ol class="q">' + "".join(f"<li><span class=n>{k}</span>{x}</li>" for k, x in enumerate(items, 1)) + "</ol>"


def qa(qs):
    """중국어 질문(병음) + 한국어 + 답 쓰는 줄"""
    rows = ""
    for k, (z, ko) in enumerate(qs, 1):
        rows += (f'<div class="dl"><div class="dw B">Q{k}</div><div>{R(z, "b")}<small class="dk">{e(ko)}</small></div></div>'
                 '<div class="dl"><div class="dw T">나</div><div class="ans"></div></div>')
    return '<div class="dlg">' + rows + "</div>"


def script(i):
    d = D[i]
    rows = "".join(f'<div class="dl"><div class="dw {s}">{e(d["who"][s])}<span>{fmt(t)}</span></div>'
                   f'<div>{zp(z, p, "b")}</div><small class="dk">{e(ko)}</small></div>' for s, t, z, p, ko in d["lines"])
    return '<div class="dlg">' + rows + "</div>"


# 구간별: (한 줄 요약, 내용 확인 질문, 이야기해 봐요 질문)
SEC = [
    ("왕위가 새 옷을 입고 왔어요. 인터넷으로 산 옷이래요. 인터넷 쇼핑을 좋아하는 왕위와, 상점에 가서 사는 게 좋다는 리밍 — 오늘의 주제가 정해져요.",
     [("王雨今天为什么特别高兴？", "왕위는 오늘 왜 특별히 기쁜가요?"), ("李明常常在网上买衣服吗？", "리밍은 인터넷으로 옷을 자주 사나요?")],
     [("你今天穿的衣服是在哪儿买的？", "오늘 입은 옷은 어디서 샀어요?")]),
    ("인터넷 쇼핑의 장점: 나갈 필요가 없고(不用出门), 없는 게 없어요(什么都有). 하지만 리밍은 기다리는 게 싫고, 선택지가 너무 많은 것도 문제라고 해요.",
     [("王雨觉得网上购物最大的好处是什么？", "왕위가 생각하는 인터넷 쇼핑의 가장 큰 장점은?"), ("李明为什么不太喜欢网上购物？", "리밍은 왜 인터넷 쇼핑을 별로 안 좋아하나요?"), ("“选择太多”会有什么问题？", "'선택지가 너무 많으면' 어떤 문제가 있나요?")],
     [("你是一个有耐心的人吗？", "당신은 참을성이 있는 사람인가요?"), ("买东西的时候，你会花很多时间选择吗？", "물건을 살 때 고르는 데 시간을 많이 쓰나요?")]),
    ("인터넷이 더 싼 이유(가게 월세가 없음)와 할인(打折). 그런데 사진과 다른 셔츠가 온 왕위의 실패담 — 그래서 사기 전에 후기(评论)를 꼼꼼히 봐요.",
     [("网上的东西为什么常常比商店里的便宜？", "인터넷 물건은 왜 상점보다 쌀 때가 많나요?"), ("王雨在网上买的那件衬衫怎么样？", "왕위가 인터넷으로 산 셔츠는 어땠나요?"), ("在网上买东西，怎么知道质量好不好？", "인터넷으로 살 때 품질은 어떻게 알 수 있나요?")],
     [("你有没有在网上买东西很失望的经历？", "인터넷으로 샀다가 크게 실망한 적이 있나요?"), ("你相信网上的评论吗？", "인터넷 후기를 믿나요?")]),
    ("상점의 장점은 체험: 직접 보고(亲眼看) 만지고(亲手摸), 입어 볼 수(试一下) 있어요. 친구와 함께 구경하는 즐거움도 있지만, 사람이 많고 줄을 서야 하는 건 단점이에요.",
     [("李明为什么喜欢去商店买东西？", "리밍은 왜 상점에서 사는 걸 좋아하나요?"), ("买衣服的时候，为什么一定要试一下？", "옷을 살 때 왜 꼭 입어 봐야 하나요?")],
     [("什么东西你一定要亲眼看、亲手摸以后才买？", "어떤 물건은 꼭 직접 보고 만져 본 뒤에 사나요?")]),
    ("왕위는 점원과 말하는 게 긴장돼서 인터넷이 편하대요. 리밍이 상점에서 쓸 두 문장을 알려 줘요: 你好，这个多少钱？ / 我可以试一下吗？",
     [("王雨为什么不太喜欢跟店员说话？", "왕위는 왜 점원과 말하는 걸 별로 안 좋아하나요?"), ("李明教了王雨哪两个句子？", "리밍은 왕위에게 어떤 두 문장을 가르쳐 줬나요?")],
     [("在商店里，你会跟店员聊天吗？", "상점에서 점원과 이야기를 나누는 편인가요?")]),
    ("정리: 인터넷은 편리·선택·가격, 상점은 체험·느낌. 절대적으로 좋은 방식은 없고, 나에게 더 맞는 방식이 있을 뿐이에요.",
     [("最后他们得出了什么结论？", "두 사람은 마지막에 어떤 결론을 내렸나요?")],
     [("听完以后，你更喜欢哪一种？为什么？", "다 듣고 나니 어느 쪽이 더 좋아요? 왜요?")]),
]
ANS = [
    "1 在网上买的新衣服昨天到了，今天终于可以穿了。 · 2 不常买，他很少在网上买东西，特别是衣服。",
    "1 方便：不用出门，网上什么都有。 · 2 要等几天才能到，他没什么耐心。 · 3 不知道应该买哪一个。",
    "1 不用付很贵的钱租一个地方，还常常打折。 · 2 和照片上的不一样，看起来很旧。 · 3 看别人的评论。",
    "1 可以亲眼看、亲手摸，马上就能穿上。 · 2 看大小和颜色是不是适合自己。",
    "1 她有点儿紧张、害怕。 · 2 你好，这个多少钱？ / 我可以试一下吗？",
    "1 没有哪一种是绝对最好的，只有哪一种更适合你自己。",
]

# 핵심 문형: (제목, 설명, [(예문, 뜻)], 내 문장 틀)
GR = [
    ("① 又…又… — ~하고 ~하다", "형용사 두 개로 장점을 한 번에 말해요.", [("现在很多人都喜欢在网上买东西，又方便又快。", "요즘 많은 사람이 인터넷 쇼핑을 좋아해요. 편리하고 빠르니까요."), ("为了买到又好又便宜的东西，我觉得花点儿时间是应该的。", "좋고 싼 물건을 사려면 시간을 좀 쓰는 게 당연하죠.")], "网上购物又＿＿又＿＿。"),
    ("② A 比 B + 형용사 / A 没有 B + 형용사", "비교할 때. 부정은 没有(~만큼 ~하지 않다).", [("网上的东西常常比商店里的便宜。", "인터넷 물건은 보통 상점보다 싸요."), ("选择和价格可能没有网上的好。", "선택과 가격은 인터넷만큼 좋지 않을 수 있어요.")], "＿＿比＿＿＿＿。"),
    ("③ 不用 / 不需要 — ~할 필요 없다", "편리함을 말할 때 자주 써요.", [("我不需要出门，不需要走路，也不需要坐车。", "나갈 필요도, 걸을 필요도, 차를 탈 필요도 없어요."), ("不用出门，听起来确实很方便。", "안 나가도 된다니, 확실히 편리하네요.")], "在网上买东西，不用＿＿＿＿。"),
    ("④ 如果…就… — 만약 ~하면 ~하다", "조건과 결과. 토론에서 '그렇다면'을 말할 때 좋아요.", [("如果很多人都说好，那我就会买。", "많은 사람이 좋다고 하면 저도 사요."), ("如果有人说不好，那我就不买了。", "누가 안 좋다고 하면 안 사요.")], "如果＿＿＿＿，我就＿＿＿＿。"),
    ("⑤ 宁愿… — 차라리 ~하겠다", "둘 중에 하나를 고를 때.", [("为了不麻烦，我宁愿去商店里买。", "번거롭지 않게, 차라리 상점에 가서 사요.")], "我宁愿＿＿＿＿，也不想＿＿＿＿。"),
    ("⑥ 只要…就… — ~하기만 하면 ~된다", "조건이 간단할 때.", [("你只要会说这两个句子，你就可以在商店里买很多东西了。", "이 두 문장만 할 줄 알면 상점에서 많은 걸 살 수 있어요.")], "只要＿＿＿＿，就＿＿＿＿。"),
    ("⑦ 但是 · 不过 · 而且 — 그러나 · 그런데 · 게다가", "장점과 단점을 이어 말할 때 토론의 뼈대가 돼요.", [("选择多是好事，但有时候，我觉得选择太多了，也是一个问题。", "선택지가 많은 건 좋지만, 너무 많은 것도 문제예요."), ("而且，网上什么都有。", "게다가 인터넷엔 없는 게 없어요.")], "＿＿＿＿很好，但是＿＿＿＿。"),
    ("⑧ 没有哪一种…只有… — 어느 것도 ~하지 않고, ~일 뿐", "오늘 에피소드의 결론 문장이에요.", [("没有哪一种是绝对最好的，只有哪一种更适合你自己。", "절대적으로 가장 좋은 건 없고, 자신에게 더 맞는 게 있을 뿐이에요.")], "没有哪一种＿＿＿＿，只有＿＿＿＿。"),
]

EXPR = [
    ("내 생각 말하기", [("我觉得网上购物更方便。", "저는 인터넷 쇼핑이 더 편하다고 생각해요."), ("对我来说，质量比价格更重要。", "저에게는 품질이 가격보다 더 중요해요.")]),
    ("동의하기", [("我同意你的看法。", "당신 생각에 동의해요."), ("你说得有道理。", "일리 있는 말이에요.")]),
    ("반대하기 (부드럽게)", [("我不太同意。", "저는 별로 동의하지 않아요."), ("我明白你的意思，但是我觉得……", "무슨 말인지 알겠지만, 제 생각엔……")]),
    ("이유 · 예 들기", [("因为在商店可以试一下。", "상점에서는 입어 볼 수 있으니까요."), ("比如说，买鞋的时候……", "예를 들면, 신발을 살 때……")]),
    ("양쪽 다 보기", [("一方面很方便，另一方面质量不一定好。", "한편으로는 편리하고, 다른 한편으로는 품질이 꼭 좋지는 않아요.")]),
    ("정리하기", [("总的来说，我更喜欢去商店买东西。", "전체적으로 보면 저는 상점에서 사는 게 더 좋아요.")]),
]

WARM = [("你喜欢买东西吗？", "쇼핑하는 거 좋아해요?"), ("你最近买了什么？在网上买的还是在商店买的？", "최근에 뭘 샀어요? 인터넷에서요, 상점에서요?"), ("你一个月在网上买几次东西？", "한 달에 인터넷으로 몇 번 사요?")]
DEEP = [
    ("选择太多是好事还是坏事？", "선택지가 너무 많은 건 좋은 일일까요, 나쁜 일일까요?"),
    ("网上的评论都是真实的吗？我们应该怎么看评论？", "인터넷 후기는 다 진짜일까요? 후기를 어떻게 봐야 할까요?"),
    ("在韩国，网上买的东西第二天就到了。你觉得这样好不好？", "한국에선 인터넷으로 산 물건이 다음 날 와요. 이게 좋기만 할까요?"),
    ("网上购物让我们买了很多不需要的东西吗？", "인터넷 쇼핑 때문에 필요 없는 물건을 많이 사게 됐을까요?"),
    ("网上购物越来越多，以后商店会不会消失？", "인터넷 쇼핑이 늘면, 앞으로 상점은 사라질까요?"),
]
ITEMS = ["衣服", "鞋", "书", "水果", "化妆品", "电脑", "家具", "眼镜"]
ITEMS_KO = ["옷", "신발", "책", "과일", "화장품", "컴퓨터", "가구", "안경"]

QUIZ = [
    ("王雨觉得网上购物最大的好处是什么？", ["方便", "颜色多", "可以试穿", "店员帮忙"], 0),
    ("李明不喜欢网上购物的原因之一是什么？", ["价格太贵", "要等很长时间", "没有手机", "不会用淘宝"], 1),
    ("网上的东西为什么常常比商店里的便宜？", ["质量一定不好", "不用付很贵的钱租一个地方", "没有人买", "东西很旧"], 1),
    ("“打折”是什么意思？", ["东西的价格变便宜了", "东西变大了", "东西到得很快", "颜色不一样"], 0),
    ("在网上买东西，怎么知道质量好不好？", ["问店员", "看别人的评论", "看广告", "等一个星期"], 1),
    ("最后他们得出什么结论？", ["网上购物一定更好", "去商店一定更好", "没有哪一种绝对最好，只有哪一种更适合自己", "最好都不买"], 2),
]

P = []

# ---------- 표지 ----------
P.append(f'''<section class="cover"><div class="stripe"></div>
<div class="ct"><h1>당근 중국어 시즌 2<br>1주차 토론 교재</h1>
<div class="cs">Chinese Daily Podcast · HSK 3–4 · 14:24 · 2026년 12월 28일 (월) 오후 7시~9시</div>
<div class="big" lang="zh-CN">网上购物还是去商店？</div>
<div class="cs" style="margin:-14px 0 22px">인터넷 쇼핑 vs 오프라인 쇼핑 — 당신은 어느 쪽?</div>
<table class="toc">
<tr><th>시작</th><td>오늘의 진행 순서 · 몸풀기 질문 · 토론에 쓰는 표현</td></tr>
<tr><th>듣기</th><td>구간 1~6 대본(병음·한국어) + 내용 확인 + 이야기해 봐요</td></tr>
<tr><th>문형</th><td>핵심 문형 8개로 내 문장 만들기 (又…又… · 比 · 不用 · 如果…就… · 宁愿 · 只要 · 但是 · 没有哪一种…)</td></tr>
<tr><th>토론</th><td>비교표 채우기 · 어디서 살까? · 깊이 토론 5문제 · 미니 디베이트</td></tr>
<tr><th>정리</th><td>복습 퀴즈 · 오늘의 한 문장 · 다음 주 예고</td></tr>
<tr><th>부록</th><td>정답 · 단어장</td></tr>
</table>
<div class="foot">함께 듣기: lkj640.github.io/carrot_chinese → 12월 28일 모임 (문장을 누르면 그 부분부터 재생 · 병음과 한국어 번역 보기)<br>
진행 순서는 예시예요. 준비 모임에서 정한 방식에 맞춰 바꿔서 써요.</div></div>
<div class="stripe"></div></section>''')

# ---------- 시작 ----------
P.append('<section class="lesson"><div class="hd"><div class="k">开始 · 시작</div><h1>오늘의 진행 순서와 몸풀기</h1></div>'
 + h("2시간", "진행 순서 (예시)")
 + '''<table class="t"><tr><th>시간</th><th>활동</th><th>교재</th></tr>
<tr><td>19:00</td><td>인사 · 몸풀기 질문 (10분)</td><td>이 쪽</td></tr>
<tr><td>19:10</td><td>구간 1~3 함께 듣기 · 내용 확인 · 이야기해 봐요 (25분)</td><td>듣기 1~3</td></tr>
<tr><td>19:35</td><td>구간 4~6 함께 듣기 · 내용 확인 · 이야기해 봐요 (25분)</td><td>듣기 4~6</td></tr>
<tr><td>20:00</td><td>쉬는 시간 (5분)</td><td></td></tr>
<tr><td>20:05</td><td>핵심 문형으로 내 문장 만들기 (15분)</td><td>문형</td></tr>
<tr><td>20:20</td><td>비교표 · 어디서 살까? · 깊이 토론 (25분)</td><td>토론 ①②③</td></tr>
<tr><td>20:45</td><td>미니 디베이트 (10분)</td><td>토론 ④</td></tr>
<tr><td>20:55</td><td>복습 퀴즈 · 오늘의 한 문장 · 다음 주 예고 (5분)</td><td>정리</td></tr></table>'''
 + box("오늘의 에피소드", f"<p>리밍(李明)과 왕위(王雨) 두 진행자가 <b>인터넷 쇼핑과 오프라인 쇼핑</b>의 장단점을 이야기해요. 편리함·선택·가격·품질·체험을 차례로 비교하고, 상점에서 쓸 두 문장 {R('你好，这个多少钱？')} / {R('我可以试一下吗？')}까지 나와요. 결론은 '나에게 맞는 쪽이 정답'.</p>", "g")
 + h("몸풀기", "가볍게 한마디씩 (짝과 묻고 답하기)") + qa(WARM)
 + "</section>")

P.append('<section class="lesson"><div class="hd"><div class="k">表达 · 표현</div><h1>토론에 쓰는 표현</h1><div class="s">토론하는 동안 이 쪽을 펼쳐 두고 골라 쓰세요.</div></div>'
 + "".join(box(t, "<p>" + "<br>".join(f"{R(z)} <span class='sm'>{e(k)}</span>" for z, k in ex) + "</p>") for t, ex in EXPR[:3])
 + "".join(box(t, "<p>" + "<br>".join(f"{R(z)} <span class='sm'>{e(k)}</span>" for z, k in ex) + "</p>") for t, ex in EXPR[3:])
 + "</section>")

# ---------- 듣기 1~6 ----------
for i, (summ, chk, talk) in enumerate(SEC):
    P.append(f'<section class="lesson{" cont" if i else ""}"><div class="hd"><div class="k">听力 {i+1} · {fmt(dstart(i))}–{fmt(dend(i))}</div><h1>{e(D[i]["title"][3:])}</h1>'
             f'<div class="s">{e(summ)}</div></div>'
             + h("대본", "李明 · 王雨") + script(i)
             + h("내용 확인", "들은 내용으로 답해 보세요") + qa(chk)
             + h("이야기해 봐요", "내 이야기로 답해 보세요") + qa(talk)
             + "</section>")

# ---------- 핵심 문형 ----------
gr = []
for k, (t, lead, exs, frame) in enumerate(GR):
    body = f'<p class="sm">{e(lead)}</p><p>' + "<br>".join(f"{R(z)}<br><span class='sm'>{e(ko)}</span>" for z, ko in exs) + f'</p><p class="sm">내 문장: <span lang="zh-CN">{e(frame)}</span></p><div class="ans"></div>'
    gr.append(box(t, body))
P.append('<section class="lesson cont gram"><div class="hd"><div class="k">句型 · 문형</div><h1>핵심 문형 8개로 내 문장 만들기</h1><div class="s">예문은 모두 영상 속 문장이에요. 틀에 맞춰 내 생각을 한 문장씩 써 보세요.</div></div>'
         + "".join('<div class="two">' + gr[j] + gr[j + 1] + "</div>" for j in range(0, 8, 2)) + "</section>")

# ---------- 토론 ----------
cell = '<td style="height:26px"></td>'
P.append('<section class="lesson"><div class="hd"><div class="k">讨论 · 토론</div><h1>인터넷 쇼핑 vs 오프라인 쇼핑</h1></div>'
 + h("토론 ①", f"좋은 점과 나쁜 점 — {R('好处')} · {R('坏处')}")
 + f'<table class="t"><tr><th></th><th>{R("好处")} 좋은 점</th><th>{R("坏处")} 나쁜 점</th></tr>'
 + f'<tr><th>{R("网上购物")}</th>{cell}{cell}</tr><tr><th></th>{cell}{cell}</tr><tr><th>{R("去商店买")}</th>{cell}{cell}</tr><tr><th></th>{cell}{cell}</tr></table>'
 + f'<p class="sm">예) {R("网上购物的好处是又方便又便宜，坏处是不能试一下。")}</p>'
 + h("토론 ②", f"어디서 살까요? — {R('这个你在哪儿买？为什么？')}")
 + '<table class="t"><tr><th>물건</th><th>网上</th><th>商店</th><th>이유 (因为……)</th></tr>'
 + "".join(f'<tr><td>{R(z)} {e(k)}</td><td>□</td><td>□</td><td></td></tr>' for z, k in zip(ITEMS, ITEMS_KO)) + "</table>"
 + h("토론 ③", "깊이 이야기하기 — 하나를 골라 2~3분씩") + qa(DEEP)
 + "</section>")

P.append('<section class="lesson cont"><div class="hd"><div class="k">讨论 · 토론 ④</div><h1>미니 디베이트</h1></div>'
 + box("주제", f'<p style="font-size:13pt">{R("网上购物比去商店买东西更好。")}</p><p class="sm">인터넷 쇼핑이 상점에서 사는 것보다 낫다.</p>', "r")
 + box("진행 방법", f'<p>① 찬성({R("正方")}) · 반대({R("反方")}) 두 팀으로 나눠요 (내 생각과 반대 팀이어도 좋아요!)<br>② 3분 준비 → 팀마다 2분 의견 → 1분 반론 → 자유 토론<br>③ 마지막에 진짜 내 생각으로 투표해요.</p>', "g")
 + '<div class="two">' + box("찬성 · 正方", '<p class="sm">이유 1</p><div class="ans"></div><p class="sm">이유 2 · 예 (比如说……)</p><div class="ans"></div>')
 + box("반대 · 反方", '<p class="sm">이유 1</p><div class="ans"></div><p class="sm">이유 2 · 예 (比如说……)</p><div class="ans"></div>') + "</div>"
 + '<p class="sm" style="margin-top:6px">※ 의견·반론에 쓸 말은 앞의 「토론에 쓰는 표현」 쪽을 보세요. (我们认为…… · 你们说……，但是……)</p>'
 + "</section>")

# ---------- 정리 ----------
P.append('<section class="lesson"><div class="hd"><div class="k">总结 · 정리</div><h1>복습 퀴즈와 오늘의 한 문장</h1></div>'
 + h("퀴즈", "알맞은 답을 고르세요")
 + ol([f'{R(q)}<br><span class="zh" lang="zh-CN">' + " &nbsp; ".join(f"{'ⓐⓑⓒⓓ'[j]} {e(o)}" for j, o in enumerate(opts)) + "</span>" for q, opts, a in QUIZ])
 + h("오늘의 한 문장", "오늘 토론을 한 문장으로")
 + f'<p>{R("对我来说，……更适合我，因为……。")}</p><div class="ans"></div><div class="ans" style="margin-top:10px"></div>'
 + box("다음 주 예고 · 1월 4일 (월)", f'<p>① 디지털 시대의 일상 2편 — <b>소셜 미디어는 좋은 걸까, 나쁜 걸까?</b> {R("社交媒体是好是坏")} (HSK 3–4, 14:51)<br>미리 생각해 오기: {R("你每天用多长时间的手机？")} 하루에 휴대폰을 얼마나 써요?</p>', "g")
 + "</section>")

# ---------- 부록 ----------
P.append('<section class="lesson"><div class="hd"><div class="k">附录 A</div><h1>정답</h1></div><div class="ans-list">'
 + "".join(f'<p><b>듣기 {i+1}</b> <span lang="zh-CN">{e(a)}</span></p>' for i, a in enumerate(ANS))
 + '<p><b>퀴즈</b> ' + " · ".join(f"{k} {'ⓐⓑⓒⓓ'[a]}" for k, (_, _, a) in enumerate(QUIZ, 1)) + "</p>"
 + f'<p><b>미니 디베이트 예시</b><br>찬성: {R("网上什么都有，而且常常打折，比商店便宜。")}<br>반대: {R("在商店可以亲眼看、亲手摸，买了马上就能用。")}</p>'
 + "</div></section>")

voc = ['<section class="lesson"><div class="hd"><div class="k">附录 B</div><h1>단어장</h1><div class="s">사이트의 \'단어장\'과 같은 내용이에요. 외운 단어는 □에 체크하세요.</div></div><div class="vcols">']
for title, rows in VOCAB:
    if title == "토론 표현": continue
    voc.append(f'<table class="t v"><tr><th colspan="2">{e(title)}</th></tr>' + "".join(
        f'<tr><td><span class="cb"></span>{zp(z, p)}</td><td>{e(ko)}</td></tr>' for z, p, ko in rows) + "</table>")
voc.append("</div></section>")
P.append("".join(voc))

CSS = open(f"{work}/../book.css", encoding="utf-8").read() + open(f"{work}/../book_zh.css", encoding="utf-8").read()
CSS += (".lesson .dlg .dl{padding:1px 0}.lesson .dl b.zh.rb{line-height:1.85;font-size:12pt}"  # 대본이 길어서 촘촘하게
        ".box{margin:6px 0}.two .box{margin:0}"
        ".lesson.cont{break-before:auto;margin-top:22px}"  # 구간을 이어서 배치해 빈 쪽을 줄여요
        ".t.v .zh.rb{line-height:1.6}.t.v td{padding:1px 6px}"
        ".gram .box{padding:7px 10px}.gram .box p{margin:3px 0}")
open(out, "w", encoding="utf-8").write(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>당근 중국어 시즌 2 · 1주차 토론 교재</title><style>{CSS}</style></head><body>{"".join(P)}</body></html>')
print("ok")
