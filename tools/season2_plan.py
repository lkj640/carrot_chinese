# 시즌 2 진행표 만들기: Chinese Daily Podcast HSK 3급 이상 중 누구나 이야기할 수 있는 일반 주제 40편, 7단원
# (중국 음식·예절·명절·중의학처럼 중국에 치우친 주제는 2026-12-20 사용자 요청으로 뺐어요)
# 실행: python3 tools/season2_plan.py  → plan.json
# 단원 순서대로 매주 월요일에 놓아요. 쉬는 주가 생기면 SKIP에 날짜를 넣으면 그 뒤가 한 주씩 밀려요.
import json, datetime as dt, os

START = dt.date(2026, 12, 28)  # 시즌 2 첫 토론 모임 (월, 오후 7~9시). 12/21은 준비 모임(meetings.json)
SKIP = set()  # 예: {dt.date(2027, 2, 8)} (설 연휴)

# (youtube, emoji, 제목, 길이, 레벨)
UNITS = [
    ("① 디지털 시대의 일상", [
        ("y5tLbhBE3hU", "🛒", "온라인 쇼핑 vs 오프라인 쇼핑 — 당신은 어느 쪽?", "14:24", "HSK 3–4"),
        ("Q1FO6dr5T_Y", "📱", "소셜 미디어는 좋은 걸까, 나쁜 걸까?", "14:51", "HSK 3–4"),
        ("z2YGfpZXPMk", "🎞️", "왜 집중이 안 될까? 숏폼 중독", "14:23", "HSK 3–5"),
        ("1rqdsL7RE6E", "🔀", "멀티태스킹의 함정 — 多任务 vs 单任务", "16:12", "HSK 3–5"),
        ("xdULRJN_RZM", "🪑", "혼자 있는 시간의 비밀스러운 힘", "11:07", "HSK 3–4"),
    ]),
    ("② 몸과 쉼", [
        ("0KnmTAOMl9E", "🍳", "하루 종일 활기찬 비결 — 아침 식사", "17:54", "HSK 3–4"),
        ("wZDej3Logc4", "🥢", "천천히 먹자! 식사 속도와 건강", "14:28", "HSK 3–4"),
        ("gaNfE8BTI_U", "😴", "왜 잘수록 더 피곤할까? 진정한 휴식", "16:49", "HSK 4–5"),
        ("JUM04yRkIS0", "🌙", "꿀잠과 스트레스 해소 — 房宽万间，卧榻三尺", "15:09", "HSK 3–5"),
        ("uRzkyLtEFcQ", "🔋", "진정한 만족(知足)이란? 번아웃에서 벗어나기", "14:17", "HSK 4–5"),
    ]),
    ("③ 삶의 속도와 단순한 삶", [
        ("ZNUbLhGqwwg", "🔁", "반복되는 일상에서 벗어나기 — 지금에 충실하기", "10:45", "HSK 3–4 (추정)"),
        ("axmAzYilZKA", "🐢", "빠른 삶 vs 느린 삶", "19:34", "HSK 3–4"),
        ("IKk8YoY4Wl8", "🏡", "도시를 떠나 시골로? 슬로우 라이프", "17:04", "HSK 3–4"),
        ("_oeqqZRVfG8", "📦", "단샤리(断舍离)로 생활 바꾸기", "18:02", "HSK 3–4"),
        ("vhsPRlbzaac", "🛌", "탕핑(躺平) — 포기일까, 새로운 각성일까?", "12:47", "HSK 3–4"),
    ]),
    ("④ 어른이 된다는 것 — 나와 가족", [
        ("MZbnUUWtZv4", "🌱", "나 정말 변했을까? 어른이 되어 가는 순간들", "19:59", "HSK 3–4"),
        ("468fViDwrlE", "👪", "효도일까, 맹종일까? — 부모의 기대와 나의 선택", "16:35", "HSK 3–4"),
        ("I_F3zDPap6o", "💍", "세대 차이와 결혼 압박", "17:05", "HSK 4–5"),
    ]),
    ("⑤ 관계 — 친구, 말, 가치관", [
        ("MRwLE_3LmmM", "🤝", "네 친구가 곧 네 미래", "15:41", "HSK 3–4"),
        ("ukBxnyM07F0", "⚖️", "논쟁에서 이길까, 관계를 지킬까?", "16:28", "HSK 3–4"),
        ("HsSxcmLyqx4", "🤫", "말을 아낄수록 운이 좋아진다? 침묵의 힘", "18:23", "HSK 3–4 (추정)"),
        ("KtbmTlU9d3M", "🥂", "진정한 친구와 술 한잔 — 酒逢知己千杯少", "13:27", "HSK 4–5"),
        ("DlhLSgjwfVU", "💬", "말의 힘과 사이버 폭력 — 众口铄金", "15:53", "HSK 4–5"),
        ("rQRUXjFpjvE", "👓", "왜 우리는 말이 안 통할까? 三观(가치관)", "14:53", "HSK 4–5"),
    ]),
    ("⑥ 일과 성장", [
        ("k9KCJsU0DKU", "👔", "면접 잘 보는 법", "21:36", "HSK 3–5"),
        ("XCMuBEthVxg", "⏰", "방법 찾기 vs 핑계 대기 — 미루기 습관", "18:37", "HSK 3–4"),
        ("rHyuQctiDZM", "🧭", "노력보다 선택이 중요한 이유", "21:21", "HSK 3–4 (추정)"),
        ("SG-DrJMd3Pc", "🍀", "성공의 비결은 운일까, 노력일까?", "16:38", "HSK 3–4"),
        ("rTOwIJeG7sM", "🚀", "완벽한 타이밍을 기다리지 마세요", "23:38", "HSK 4–5"),
        ("UKUY_0HSRE8", "🧗", "꾸준히 할수록 포기하고 싶은 이유 — 슬럼프 극복", "16:44", "HSK 4–5"),
        ("uFvhaBxrs7k", "📈", "마태효과로 정체기 돌파하기", "18:11", "HSK 3–5"),
    ]),
    ("⑦ 행복과 인생의 지혜", [
        ("pRNHDkGbgGE", "☀️", "불안에서 행복으로 — 소확행 찾기", "19:59", "HSK 3+"),
        ("0WsXRQFkY4s", "😊", "행복에 관한 이야기", "16:58", "HSK 3+"),
        ("GlB6jmjjem8", "🌾", "인생이 화려하지 않다면 어떡하죠?", "10:59", "HSK 3+"),
        ("Vpt3C2LEuSY", "🌫️", "미래가 불확실할 때", "12:49", "HSK 3–4 (추정)"),
        ("cDwz6q9x9Dg", "🔗", "모든 만남에는 이유가 있다 (인생의 법칙 1)", "18:17", "HSK 4"),
        ("mw4GahbLciQ", "🧩", "모든 일엔 이유가 있다 (인생의 법칙 2)", "18:39", "HSK 4–5"),
        ("diIpII_ceQo", "💧", "모든 일에는 때가 있다 — 水到渠成 (인생의 법칙 3)", "13:05", "HSK 4–5"),
        ("d0Ixh4Wlby4", "🐎", "말을 잃은 것이 행운? — 塞翁失马", "20:02", "HSK 4–5"),
        ("GnTfG-xJ8Xg", "⛰️", "고생 끝에 낙 — 쉬운 선택이 힘든 삶을 만든다", "16:03", "HSK 4–5"),
    ]),
]

assert START.weekday() == 0 and all(k.weekday() == 0 for k in SKIP)
stages = []
d, week = START, 1
for title, eps in UNITS:
    ws = []
    for yt, em, t, dur, lv in eps:
        while d in SKIP:
            d += dt.timedelta(days=7)
        ws.append({"week": week, "date": d.isoformat(), "youtube": yt, "emoji": em,
                   "title": t, "duration": dur, "level": lv, "tip": lv})
        d += dt.timedelta(days=7)
        week += 1
    stages.append({"title": title, "weeks": ws})

ids = [w["youtube"] for s in stages for w in s["weeks"]]
assert len(ids) == len(set(ids))
n = len(ids)
plan = {
    "title": f"시즌 2 · 주제로 이야기하는 중국어 (HSK 3급 이상)",
    "source": f"Chinese Daily Podcast (YouTube) · HSK 3급 이상 {n}편",
    "sourceUrl": "https://www.youtube.com/@ChineseDailyPodcast",
    "playlist": "https://www.youtube.com/@ChineseDailyPodcast/videos",
    "playlistLabel": "▶ Chinese Daily Podcast 채널 전체 보기",
    "start": START.isoformat(),
    "note": f"매주 월요일 오후 7시부터 2시간, 한 편씩 듣고 함께 이야기해요. 누구나 자기 경험으로 이야기할 수 있는 일상·삶의 주제 {n}편을 {len(UNITS)}단원으로 묶었어요. "
            "레벨은 채널 표기를 따랐고, '추정'은 채널에 레벨 표기가 없어 내용으로 짐작한 거예요. 모임 날짜는 사정에 따라 바뀔 수 있어요.",
    "stages": stages,
}
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(root, "plan.json"), "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(n, "weeks,", START, "→", stages[-1]["weeks"][-1]["date"])
for s in stages:
    print(s["title"], [(w["week"], w["date"][5:]) for w in s["weeks"]])
