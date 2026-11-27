"""6주차 직업 소개 교재(workbook.html) 만들기 → Chrome으로 PDF 출력.
python3 tools/2026-12-03/build_book.py tools/2026-12-03 meetings/2026-12-03/workbook.html
"""
import sys, html
work, out = sys.argv[1:3]
sys.path.insert(0, work)
from lines import L
from vocab import VOCAB
sys.path.insert(0, f"{work}/..")
from ruby import zp

e = lambda s: html.escape(s, quote=False)
fmt = lambda t: f"{int(t)//60}:{int(t)%60:02d}"

# 대화별로 묶기: [(제목, 화자이름, [줄...])]
D = []
for x in L:
    if x[0] == "H":
        D.append({"title": x[1], "who": x[2], "lines": []})
    else:
        D[-1]["lines"].append(x)

def dstart(i): return D[i]["lines"][0][1]
def dend(i): return D[i + 1]["lines"][0][1] if i + 1 < len(D) else 18 * 60 + 30

def zh(s): return f'<span class="zh" lang="zh-CN">{e(s)}</span>'

def dialog(i):
    d = D[i]
    rows = []
    for s, t, z, py, ko in d["lines"]:
        if s not in "AB":
            continue
        rows.append(f'<div class="dl"><div class="dw {s}">{e(d["who"][s])}<span>{fmt(t)}</span></div>'
                    f'<div>{zp(z, py, "b")}</div><small class="dk">{e(ko)}</small></div>')
    scene = d["lines"][0]
    return (f'<h3 class="scene"><span class="sn">대화 {i+1}</span> {zh(scene[2])} <span class="sk">{e(scene[4])} · {fmt(scene[1])}</span></h3>'
            '<div class="dlg">' + "".join(rows) + "</div>")

def words(i, j):
    # 대화마다 표 하나씩, 두 표를 나란히 (이번 주는 대화가 길어서 자리를 아껴요)
    out = []
    for k in (i, j):
        tr = "".join(f'<tr><td class="wz">{zp(z, py)}</td><td>{e(ko)}</td></tr>'
                     for s, t, z, py, ko in D[k]["lines"] if s == "V")
        out.append(f'<table class="t words" style="flex:1"><tr><th colspan="2">대화 {k+1}</th></tr>' + tr + "</table>")
    return '<div class="two">' + "".join(out) + "</div>"

def h(tag, title): return f'<h2><span class="tag">{tag}</span>{title}</h2>'

def lesson(no, i, title, goals):
    g = "".join(f"<li>{x}</li>" for x in goals)
    return (f'<section class="lesson"><div class="hd"><div class="k">LESSON {no} · {fmt(dstart(i))}–{fmt(dend(i+1))}</div><h1>{title}</h1>'
            f'<div class="s">영상 대화 {i+1} · 대화 {i+2}</div></div><div class="goal"><b>오늘의 목표</b><ul>{g}</ul></div>'
            + h("대화", "영상 속 대화") + dialog(i) + dialog(i + 1))

def ol(items):
    return '<ol class="q">' + "".join(f"<li><span class=n>{k}</span>{x}</li>" for k, x in enumerate(items, 1)) + "</ol>"

B = '<span class="bl"></span>'
BS = '<span class="bl s"></span>'

def say(*qs):
    rows = ""
    for who, q, hint in qs:
        rows += (f'<div class="dl"><div class="dw B">{who}</div><div><b class="zh" lang="zh-CN">{e(q)}</b><small>{e(hint)}</small></div></div>'
                 '<div class="dl"><div class="dw T">나</div><div class="ans"></div></div>')
    return '<div class="dlg">' + rows + "</div>"

def box(title, body, cls="y"):
    return f'<div class="box {cls}"><b>{title}</b>{body}</div>'


def Z(s): return f'<span class="zh" lang="zh-CN">{s}</span>'

P = []

# ---------- 표지 ----------
P.append(f'''<section class="cover"><div class="stripe"></div>
<div class="ct"><h1>왕초보 중국어<br>직업 소개 교재</h1>
<div class="cs">Learn Chinese with Pipo · HSK 1~2 대화 6주차 · 18:30</div>
<div class="big" lang="zh-CN">你在哪儿工作？</div>
<table class="toc">
<tr><th>시작</th><td>직업 이름 · 시간 말하기 · 이번 주 대화 순서</td></tr>
<tr><th>LESSON 1</th><td>새 이웃 · 카페에서 (一家 · 几点上班 · 怎么样 · 想当)</td></tr>
<tr><th>LESSON 2</th><td>퇴근 후 · 채용 박람회 (동사 + 了 + 수량 · 要 · 过 · 几点到几点)</td></tr>
<tr><th>LESSON 3</th><td>첫 출근 · 점심시간 (别 · 应该 · 负责 · 多久了)</td></tr>
<tr><th>LESSON 4</th><td>직업 계획 · 주말 아르바이트 (打算 · 为什么 · 什么样的 · 会)</td></tr>
<tr><th>LESSON 5</th><td>친구의 새 직장 · 꿈 이야기 (听说 · 比以前 · 更 · 所以)</td></tr>
<tr><th>부록</th><td>정답 · 일 이야기 질문과 대답 총정리 · 단어장</td></tr>
</table>
<div class="foot">함께 듣기: lkj640.github.io/carrot_chinese → 12월 3일 모임 (문장을 누르면 그 부분부터 재생 · 병음과 한국어 번역 보기)<br>
각 레슨 구성: 오늘의 목표 → 영상 속 대화 → 핵심 문법 → 단어 → 연습 문제 → 말하기</div></div>
<div class="stripe"></div></section>''')

# ---------- 시작 ----------
P.append('<section class="lesson"><div class="hd"><div class="k">开始 · 시작</div><h1>시작하기 전에: 직업과 시간</h1></div>'
 + box("이번 주는 이런 영상이에요", "<p>새 이웃, 카페, 퇴근길, 채용 박람회, 첫 출근, 점심시간, 아르바이트 면접, 꿈 이야기까지 — <b>일과 직장 생활</b>에 관한 열 개의 대화예요. 지금까지 영상 중 가장 길어서(18분) 대화 하나가 15~19줄이에요. 이번 주는 <b>대화 두세 개</b>를 골라 완전히 내 것으로 만드는 걸 목표로 해 보세요.</p>", "g")
 + h("직업", "이번 영상 + 지난 주차에 나온 직업") + f'''
<table class="t"><tr><th>이번 영상</th><td>{Z("医生")} 의사 · {Z("老师")} 선생님 · {Z("销售")} 영업 · {Z("设计师")} 디자이너 · {Z("经理")} 매니저 · {Z("员工")} 직원 · {Z("咖啡师")} 바리스타 · {Z("作家")} 작가</td></tr>
<tr><th>지난 주차</th><td>{Z("工程师")} 엔지니어 · {Z("护士")} 간호사 · {Z("记者")} 기자 · {Z("摄影师")} 사진작가 · {Z("学生")} 학생</td></tr></table>
<p class="sm">※ 직업 말하기 두 가지: {Z("我是医生。")} 저는 의사예요. · {Z("我做销售。")} 영업 일을 해요.</p>
''' + h("시간 말하기", "출근 시간 · 근무 시간")
 + '<div class="two">' + box("몇 시? = 几点", f'<p>{Z("你每天几点上班？")} 매일 몇 시에 출근해요?<br>→ {Z("我早上八点上班。")}<br>{Z("中午十二点休息。")} 낮 12시에 쉬어요.</p><p class="sm">早上 아침 · 上午 오전 · 中午 낮 · 下午 오후 · 晚上 저녁</p>')
 + box("~부터 ~까지 = …到…", f'<p>{Z("工作时间是几点到几点？")}<br>→ {Z("上午九点到下午六点。")}<br>{Z("周一到周五")} 월요일부터 금요일까지<br>{Z("一个小时")} 한 시간 (기간)</p>') + "</div>"
 + h("10가지 장면", "이번 영상에 나오는 대화")
 + '<table class="t scenes">' + "".join(
     f'<tr><td>대화 {i+1}</td><td>{fmt(dstart(i))}</td><td>{zh(D[i]["lines"][0][2])}</td><td>{e(D[i]["lines"][0][4])}</td></tr>' for i in range(10)) + "</table>"
 + "</section>")

# ---------- LESSON 1 ----------
P.append(lesson(1, 0, "새 이웃 · 카페에서 오랜만에", [
    "<b>我在一家…工作</b>로 일하는 곳을 말할 수 있다.",
    "<b>你每天几点上班？</b>으로 출근 시간을 묻고 답할 수 있다.",
    "<b>…怎么样？ — 还不错，但是…</b>로 일에 대한 느낌을 말할 수 있다."])
 + h("문법", "一家 · 几点上班 · 怎么样 · 想当")
 + '<div class="two">' + box("① 在 + 一家 + 장소 + 工作", f'<p>{Z("我在一家医院工作。")} 병원에서 일해요.<br>{Z("我在一家公司工作。")} 한 회사에서 일해요.</p><p class="sm">家 jiā = 회사·가게·병원을 세는 말 (一家 yì jiā)</p>')
 + box("② 几点 + 동사 = 몇 시에 ~해요?", f'<p>{Z("你每天几点上班？")} → {Z("我早上八点上班。")}<br>{Z("我也是八点。")} 저도 8시예요.<br>{Z("那我们可以一起出门。")} 그럼 같이 나가요.</p><p class="sm">시간은 동사 앞에! ✗ 我上班八点</p>') + "</div>"
 + '<div class="two">' + box("③ …怎么样？ = ~는 어때요?", f'<p>{Z("销售工作怎么样？")} 영업 일은 어때요?<br>→ {Z("还不错，但是压力有点儿大。")}<br>괜찮은데 스트레스가 좀 있어요.</p>')
 + box("④ 毕业以后想做什么？ — 我想当…", f'<p>{Z("毕业以后想做什么？")} 졸업하면 뭐 하고 싶어요?<br>→ {Z("我想当老师。")} 선생님이 되고 싶어요.<br>{Z("我很喜欢教书。")} 가르치는 걸 좋아해요.</p>') + "</div>"
 + box("⑤ 附近的… · 真方便 · 一定能做好的", f'<p>{Z("我在附近的小学工作。")} 근처 초등학교에서 일해요. · {Z("很近，真方便！")} · {Z("加油！你一定能做好的。")} 힘내요! 꼭 잘할 거예요.</p>', "g")
 + h("단어", "대화 1·2 핵심 단어") + words(0, 1)
 + h("연습 A", "알맞은 말을 골라 넣으세요. (家 · 几点 · 怎么样 · 想当)")
 + ol([f'我在一 {BS} 医院工作。', f'你每天 {BS} 上班？', f'销售工作 {BS}？', f'我 {BS} 老师。'])
 + h("말하기", "새 이웃에게 내 일을 소개해 보세요 (학생이면 你在哪儿学习？)")
 + say(("李明", "你在哪儿工作？你喜欢你的工作吗？", "어디에서 일하세요? 일은 마음에 드세요?"))
 + "</section>")

# ---------- LESSON 2 ----------
P.append(lesson(2, 2, "퇴근 후 · 채용 박람회", [
    "<b>今天开了三个会</b>처럼 오늘 한 일을 말할 수 있다.",
    "<b>要 + 동사</b>로 '~해야 한다', <b>동사 + 过</b>로 '~해 본 적 있다'를 말할 수 있다.",
    "<b>几点到几点</b>으로 근무 시간을 물을 수 있다."])
 + h("문법", "了 + 수량 · 要 · 过 · 到")
 + '<div class="two">' + box("① 동사 + 了 + 수량 = ~를 …했다", f'<p>{Z("今天开了三个会。")} 오늘 회의를 세 번 했어요.<br>{Z("我写了很多报告。")} 보고서를 많이 썼어요.<br>{Z("你今天做了什么？")} 오늘 뭐 했어요?</p>')
 + box("② 要 + 동사 = ~해야 한다", f'<p>{Z("你的工作总是要写报告吗？")} 늘 보고서를 써야 해요?<br>→ {Z("对，每周都要写。")} 네, 매주 써야 해요.</p><p class="sm">每 + 시간 + 都 = ~마다 (每天都 · 每周都)</p>') + "</div>"
 + '<div class="two">' + box("③ 동사 + 过 = ~해 본 적 있다", f'<p>{Z("你有工作经验吗？")} 일한 경험 있어요?<br>→ {Z("有一点儿。我在学校做过实习。")}<br>{Z("做了多长时间？")} → {Z("做了三个月。")}</p>')
 + box("④ …到… = ~부터 ~까지", f'<p>{Z("工作时间是几点到几点？")}<br>→ {Z("上午九点到下午六点。")}<br>{Z("周末休息吗？")} → {Z("休息。")}</p>') + "</div>"
 + box("⑤ 听起来很辛苦 · 你们公司招人吗？", f'<p>{Z("听起来很辛苦。")} 듣기만 해도 힘들겠네요. → {Z("还好。")} 괜찮아요. · {Z("请问你们公司招人吗？")} 혹시 사람을 뽑나요? · {Z("有问题可以问我。")}</p>', "g")
 + h("단어", "대화 3·4 핵심 단어") + words(2, 3)
 + h("연습 A", "알맞은 말을 넣으세요. (了 · 要 · 过 · 到)")
 + ol([f'今天开 {BS} 三个会。', f'每周都 {BS} 写。', f'我在学校做 {BS} 实习。', f'上午九点 {BS} 下午六点。'])
 + h("연습 B", "( ) 안의 내용으로 대답해 보세요.")
 + ol([f'你有工作经验吗？ (조금 · 인턴 해 봤어요) → {B}', f'工作时间是几点到几点？ (9시~6시) → {B}'])
 + h("말하기", "동료와 채용 담당자에게 대답해 보세요")
 + say(("동료", "今天工作累吗？", "오늘 일 힘들었어요?"), ("담당자", "你有工作经验吗？", "일한 경험 있어요?"))
 + "</section>")

# ---------- LESSON 3 ----------
P.append(lesson(3, 4, "첫 출근 날 · 점심시간", [
    "<b>我是新来的员工</b>으로 첫 출근 인사를 할 수 있다.",
    "<b>别紧张 · 我应该做什么？</b>로 격려하고 질문할 수 있다.",
    "<b>你在公司工作多久了？</b>로 근무 기간을 물을 수 있다."])
 + h("문법", "别 · 应该 · 负责 · 多久了")
 + '<div class="two">' + box("① 别 + 동사 = ~하지 마", f'<p>{Z("别紧张，大家都很友好。")}<br>긴장하지 마요, 다들 친절해요.<br>{Z("别着急。")} 서두르지 마요.</p>')
 + box("② 应该 + 동사 = ~해야 한다", f'<p>{Z("我应该做什么？")} 제가 뭘 하면 될까요?<br>→ {Z("先跟我来。")} 먼저 저를 따라와요.</p><p class="sm">先 = 먼저 · 跟 + 사람 = ~와 함께</p>') + "</div>"
 + '<div class="two">' + box("③ 负责 + 일 = ~을 맡다", f'<p>{Z("我的工作是什么？")} 제 업무는 뭔가요?<br>→ {Z("你负责市场部的工作。")} 마케팅부 일을 맡아요.<br>→ {Z("好的，我会努力的！")} 열심히 하겠습니다!</p>')
 + box("④ 多久了 · 有多长时间", f'<p>{Z("你在公司工作多久了？")} → {Z("两年了。")}<br>{Z("午休有多长时间？")} → {Z("一个小时。")}<br>{Z("够了。")} 충분하네요.</p>') + "</div>"
 + box("⑤ 感觉怎么样？ · 试试 · 推荐", f'<p>{Z("感觉怎么样？")} 느낌이 어때요? → {Z("还不错，同事们都很好。")} · {Z("我今天也要试试。")} 저도 먹어 볼래요. · {Z("推荐你吃这里的面。")}</p>', "g")
 + h("단어", "대화 5·6 핵심 단어") + words(4, 5)
 + h("연습 A", "알맞은 말을 넣으세요. (别 · 应该 · 负责 · 多久)")
 + ol([f'{BS} 紧张。', f'我 {BS} 做什么？', f'你 {BS} 市场部的工作。', f'你在公司工作 {BS} 了？'])
 + h("연습 B", "상황에 맞는 말을 고르세요.")
 + '<table class="t match"><tr><td>① 첫 출근해서 인사할 때</td><td>ⓐ 别紧张。</td></tr><tr><td>② 일을 맡았을 때</td><td>ⓑ 有问题随时问我。</td></tr><tr><td>③ 긴장한 신입에게</td><td>ⓒ 早上好！我是新来的员工。</td></tr><tr><td>④ 도와주겠다고 할 때</td><td>ⓓ 我会努力的！</td></tr></table>'
 + h("말하기", "매니저와 선배 동료에게 대답해 보세요")
 + say(("张经理", "今天是你第一天上班吧？", "오늘이 첫 출근이죠?"), ("동료", "感觉怎么样？", "느낌이 어때요?"))
 + "</section>")

# ---------- LESSON 4 ----------
P.append(lesson(4, 6, "직업 계획 · 주말 아르바이트", [
    "<b>你打算一直做现在的工作吗？</b>로 앞으로의 계획을 물을 수 있다.",
    "<b>为什么 · 什么样的</b>로 이유와 종류를 물을 수 있다.",
    "<b>我会做咖啡</b>처럼 할 줄 아는 일을 말할 수 있다."])
 + h("문법", "打算 · 为什么 · 什么样的 · 会")
 + '<div class="two">' + box("① 打算 + 一直 + 동사", f'<p>{Z("你打算一直做现在的工作吗？")}<br>지금 일을 계속할 생각이에요?<br>→ {Z("还没想好。")} 아직 못 정했어요.<br>→ {Z("我想换一个工作。")} 일을 바꾸고 싶어요.</p>')
 + box("② 为什么 = 왜", f'<p>{Z("为什么要换？")} 왜 바꾸려고요?<br>→ {Z("现在的工作太累了。")} 지금 일이 너무 힘들어서요.<br>{Z("我理解。")} 이해해요.</p>') + "</div>"
 + '<div class="two">' + box("③ 什么样的 + 명사 = 어떤 ~", f'<p>{Z("你想找什么样的工作？")}<br>→ {Z("我想找工作时间短一点儿的。")}<br>근무 시간이 좀 짧은 걸요.</p><p class="sm">형용사 + 一点儿 = 좀 더 ~한 (短一点儿 · 近一点儿)</p>')
 + box("④ 会 + 동사 = ~할 줄 안다 (2주차 복습)", f'<p>{Z("你会做什么？")} 뭘 할 줄 알아요?<br>→ {Z("我会做咖啡。")} 커피 만들 줄 알아요.<br>{Z("我会好好工作的。")} 열심히 일할게요. (会…的 = ~할 거예요)</p>') + "</div>"
 + box("⑤ 돈 이야기 · 시작하기", f'<p>{Z("工资怎么算？")} 급여는 어떻게 돼요? → {Z("一天一百元。")} 하루 100위안 · {Z("你什么时候可以开始？")} → {Z("这个周末就可以。")} · {Z("欢迎你加入！")}</p>', "g")
 + h("단어", "대화 7·8 핵심 단어") + words(6, 7)
 + h("연습 A", "알맞은 말을 넣으세요. (打算 · 为什么 · 什么样 · 会)")
 + ol([f'你 {BS} 一直做现在的工作吗？', f'{BS} 要换？', f'你想找 {BS} 的工作？', f'我 {BS} 做咖啡。'])
 + h("연습 B", "중국어로 옮겨 보세요.")
 + ol([f'이번 주말부터 바로 할 수 있어요. → {B}', f'컴퓨터 프로그래밍을 배우고 싶어요. → {B}'])
 + h("말하기", "가게 사장님과 친구에게 대답해 보세요")
 + say(("사장", "你会做什么？", "뭘 할 줄 알아요?"), ("친구", "你打算一直做现在的工作吗？", "지금 일을 계속할 거예요?"))
 + "</section>")

# ---------- LESSON 5 ----------
P.append(lesson(5, 8, "친구의 새 직장 · 꿈 이야기", [
    "<b>听说…</b>로 들은 소식을 꺼낼 수 있다.",
    "<b>比以前轻松 · 更好</b>로 예전과 비교할 수 있다.",
    "<b>你的梦想是什么？ 我想当…</b>으로 꿈을 말할 수 있다."])
 + h("문법", "听说 · 比以前 · 更 · 所以")
 + '<div class="two">' + box("① 听说 + 문장 = ~라던데", f'<p>{Z("听说你换工作了？")} 너 직장 옮겼다며?<br>→ {Z("对，上个月换的。")} 응, 지난달에 옮겼어.</p><p class="sm">上个月 지난달 · 下个月 다음 달 (4주차)</p>')
 + box("② 比以前 + 형용사 / 更 + 형용사", f'<p>{Z("很好，比以前轻松。")} 좋아, 전보다 편해.<br>{Z("工资比以前高吗？")} 월급은 전보다 많아?<br>→ {Z("差不多，但是工作环境更好。")}</p><p class="sm">更 gèng = 더</p>') + "</div>"
 + '<div class="two">' + box("③ 所以 = 그래서 · 适合 + 사람", f'<p>{Z("我很喜欢看书，所以这个工作很适合我。")}<br>책을 좋아해서 이 일이 나한테 딱 맞아.<br>{Z("我很满意。")} 아주 만족해.</p>')
 + box("④ 꿈 말하기", f'<p>{Z("你的梦想是什么？")} 꿈이 뭐예요?<br>→ {Z("我想开一家自己的店。")} 내 가게를 열고 싶어요.<br>→ {Z("我想当作家。")} 작가가 되고 싶어요.</p>') + "</div>"
 + box("⑤ 응원하는 말", f'<p>{Z("真为你高兴！")} 내 일처럼 기뻐! · {Z("你一定能实现梦想！")} 꼭 꿈을 이룰 거예요! · {Z("慢慢来，不要着急。")} · {Z("为梦想加油！")}</p>', "g")
 + h("단어", "대화 9·10 핵심 단어") + words(8, 9)
 + h("연습 A", "알맞은 말을 넣으세요. (听说 · 比 · 更 · 所以)")
 + ol([f'{BS} 你换工作了？', f'新工作 {BS} 以前轻松。', f'工作环境 {BS} 好。', f'我很喜欢看书，{BS} 这个工作很适合我。'])
 + h("연습 B", "중국어로 옮겨 보세요.")
 + ol([f'꿈이 뭐예요? → {B}', f'저는 작가가 되고 싶어요. → {B}'])
 + h("최종 미션", "나의 일과 꿈 소개하기")
 + f'''<table class="t mine"><tr><th>순서</th><th>패턴</th><th>나의 문장</th></tr>
<tr><td>① 직업</td><td>{Z("我是… / 我做…")}</td><td></td></tr>
<tr><td>② 일하는 곳</td><td>{Z("我在一家…工作。")}</td><td></td></tr>
<tr><td>③ 근무 시간</td><td>{Z("我每天…点上班，…点下班。")}</td><td></td></tr>
<tr><td>④ 일이 어때요</td><td>{Z("我的工作还不错，但是…")}</td><td></td></tr>
<tr><td>⑤ 일한 기간</td><td>{Z("我在…工作…年了。")}</td><td></td></tr>
<tr><td>⑥ 꿈</td><td>{Z("我的梦想是… / 我想当…")}</td><td></td></tr></table>'''
 + box("예시", f'<p>{Z("我是老师，我在一家中学工作。我每天早上八点上班，下午五点下班。我的工作还不错，但是有点儿忙。我在这个学校工作十年了。我的梦想是开一家自己的书店，因为我很喜欢看书。")}</p><p class="sm">因为 yīnwèi = 왜냐하면</p>')
 + h("자기 점검", "이제 할 수 있나요?")
 + '<ul class="chk"><li>직업과 일하는 곳을 말할 수 있다. (我是… · 我在一家…工作)</li><li>출근 시간과 근무 시간을 말할 수 있다. (几点上班 · …到…)</li><li>오늘 한 일을 了로 말할 수 있다.</li><li>别 · 应该 · 要 · 过를 쓸 수 있다.</li><li>为什么 · 什么样的로 물을 수 있다.</li><li>比以前 · 更로 비교하고, 꿈을 말할 수 있다.</li></ul>'
 + "</section>")

# ---------- 부록 ----------
P.append(f'''<section class="lesson"><div class="hd"><div class="k">附录 A</div><h1>정답</h1></div><div class="ans-list">
<p><b>Lesson 1</b> A: 1 家 · 2 几点 · 3 怎么样 · 4 想当 &nbsp;|&nbsp; 말하기 예) 我在一家公司工作。 · 喜欢，但是很忙。</p>
<p><b>Lesson 2</b> A: 1 了 · 2 要 · 3 过 · 4 到 &nbsp;|&nbsp; B: 1 有一点儿。我做过实习。 · 2 上午九点到下午六点。</p>
<p><b>Lesson 3</b> A: 1 别 · 2 应该 · 3 负责 · 4 多久 &nbsp;|&nbsp; B: ①ⓒ ②ⓓ ③ⓐ ④ⓑ</p>
<p><b>Lesson 4</b> A: 1 打算 · 2 为什么 · 3 什么样 · 4 会 &nbsp;|&nbsp; B: 1 这个周末就可以。 · 2 我想学电脑编程。</p>
<p><b>Lesson 5</b> A: 1 听说 · 2 比 · 3 更 · 4 所以 &nbsp;|&nbsp; B: 1 你的梦想是什么？ · 2 我想当作家。</p>
</div>
<div class="hd" style="margin-top:26px"><div class="k">附录 B</div><h1>일 이야기 질문과 대답 총정리</h1></div>
<table class="t"><tr><th>묻는 것</th><th>질문</th><th>대답</th></tr>
<tr><td>일하는 곳</td><td>{Z("你在哪儿工作？")}</td><td>{Z("我在一家公司工作。")}</td></tr>
<tr><td>하는 일</td><td>{Z("你做什么工作？")}</td><td>{Z("我是医生。 / 我做销售。")}</td></tr>
<tr><td>출근 시간</td><td>{Z("你每天几点上班？")}</td><td>{Z("我早上八点上班。")}</td></tr>
<tr><td>근무 시간</td><td>{Z("工作时间是几点到几点？")}</td><td>{Z("上午九点到下午六点。")}</td></tr>
<tr><td>일이 어때요</td><td>{Z("工作怎么样？")}</td><td>{Z("还不错，但是压力有点儿大。")}</td></tr>
<tr><td>경험</td><td>{Z("你有工作经验吗？")}</td><td>{Z("有一点儿。我做过实习。")}</td></tr>
<tr><td>근무 기간</td><td>{Z("你在公司工作多久了？")}</td><td>{Z("两年了。")}</td></tr>
<tr><td>계획</td><td>{Z("你打算一直做现在的工作吗？")}</td><td>{Z("还没想好。 / 我想换一个工作。")}</td></tr>
<tr><td>할 줄 아는 일</td><td>{Z("你会做什么？")}</td><td>{Z("我会做咖啡。")}</td></tr>
<tr><td>꿈</td><td>{Z("你的梦想是什么？")}</td><td>{Z("我想当作家。")}</td></tr></table>
</section>''')

voc = ['<section class="lesson"><div class="hd"><div class="k">附录 C</div><h1>단어장</h1><div class="s">사이트의 \'단어장\'과 같은 내용이에요. 외운 단어는 □에 체크하세요.</div></div><div class="vcols">']
for title, rows in VOCAB:
    voc.append(f'<table class="t v"><tr><th colspan="2">{e(title)}</th></tr>' + "".join(
        f'<tr><td><span class="cb"></span>{zp(z, py)}</td><td>{e(ko)}</td></tr>' for z, py, ko in rows) + "</table>")
voc.append("</div></section>")
P.append("".join(voc))


CSS = open(f"{work}/../book.css", encoding="utf-8").read() + open(f"{work}/../book_zh.css", encoding="utf-8").read()
CSS += ".lesson .dlg .dl{padding:1px 0}.lesson .dl b.zh.rb{line-height:1.85;font-size:12pt}"  # 이번 주는 대화가 15~19줄이라 더 촘촘하게
open(out, "w", encoding="utf-8").write(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>중국어 직업 소개 교재 6주차</title><style>{CSS}</style></head><body>{"".join(P)}</body></html>')
print("ok")
