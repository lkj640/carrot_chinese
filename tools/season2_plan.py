# 시즌 2 진행표 만들기: Chinese Daily Podcast HSK 3급 이상, 주제별 8단원 + 명절 특집
# 실행: python3 tools/season2_plan.py  → plan.json
# 단원 순서대로 매주 월요일에 놓고, 명절 특집은 SPECIAL의 날짜에 끼워 넣어요.
import json, datetime as dt, os

START = dt.date(2026, 12, 28)  # 시즌 2 첫 토론 모임 (월, 오후 7~9시). 12/21은 준비 모임(meetings.json)

# (youtube, emoji, 제목, 길이, 레벨)
UNITS = [
    ("① 먹고 마시는 중국", [
        ("qAbVNWgPRJE", "🍜", "중국 식당에서 자신 있게 주문하기", "14:49", "HSK 3–4"),
        ("tQKsIFE-Y0g", "🥢", "중국 식탁 예절 — 흔한 실수 피하기", "16:19", "HSK 3–4"),
        ("ShLuafrl4BU", "🌶️", "중국 8대 요리 — 기후와 지리가 만든 맛", "17:04", "HSK 3–4"),
        ("U2BFzltZWSo", "🍢", "深夜烧烤 — 밤거리 꼬치 문화", "15:18", "HSK 3–4"),
        ("to9iLQPVJno", "🧋", "중국 젊은이들은 왜 버블티를 좋아할까?", "15:58", "HSK 3–5"),
    ]),
    ("② 몸과 마음의 양생", [
        ("0KnmTAOMl9E", "🍳", "하루 종일 활기찬 비결 — 아침 식사", "17:54", "HSK 3–4"),
        ("nhc2fTDBq4o", "🍵", "적게 먹어야 장수한다 — 옛 양생의 지혜", "13:58", "HSK 4–5"),
        ("dO63hKal_Gk", "🌬️", "중국 문화 속 气(기)의 비밀", "17:41", "HSK 3–4"),
        ("1zv-ivTpPjE", "☯️", "늘 피곤하다면? 음양(阴阳)의 균형", "14:05", "HSK 4–5"),
        ("gaNfE8BTI_U", "😴", "为什么越睡越累？ 진정한 휴식", "16:49", "HSK 4–5"),
    ]),
    ("③ 중국인의 속마음 읽기", [
        ("9joCykBpl3I", "🙊", "客套话 — 중국인의 빈말과 예의", "15:14", "HSK 3–4 (추정)"),
        ("IwGR-KzTKmY", "🎭", "面子(체면) 문화 완벽 가이드", "17:39", "HSK 3–4 (추정)"),
        ("ikuM3nphvs4", "🔮", "중국의 흔한 미신과 금기", "15:54", "HSK 3–4 (추정)"),
        ("blhXLUSUZTk", "💒", "중국 결혼식에 갈 때 주의할 점", "12:34", "HSK 3–4"),
        ("3PaJCEUH7yg", "🍻", "年会 — 회식 자리 배치·건배·술 거절하기", "17:21", "HSK 4–5"),
    ]),
    ("④ 세대와 가족, 청년의 선택", [
        ("MZbnUUWtZv4", "🌱", "나 정말 변했을까? 어른이 되어 가는 순간들", "19:59", "HSK 3–4"),
        ("468fViDwrlE", "👪", "효도일까, 맹종일까? — 가족의 압박", "16:35", "HSK 3–4"),
        ("vhsPRlbzaac", "🛌", "탕핑(躺平)은 포기일까, 새로운 각성일까?", "12:47", "HSK 3–4"),
        ("IKk8YoY4Wl8", "🏡", "청년들은 왜 시골 슬로우 라이프에 열광할까?", "17:04", "HSK 3–4"),
        ("I_F3zDPap6o", "💍", "세대 차이와 결혼 압박(代沟与催婚)", "17:05", "HSK 4–5"),
    ]),
    ("⑤ 디지털 시대의 삶", [
        ("y5tLbhBE3hU", "🛒", "온라인 쇼핑 vs 오프라인 쇼핑", "14:24", "HSK 3–4"),
        ("Q1FO6dr5T_Y", "📱", "소셜 미디어와 현대인의 삶", "14:51", "HSK 3–4"),
        ("z2YGfpZXPMk", "🎞️", "왜 집중이 안 될까? 숏폼 중독", "14:23", "HSK 3–5"),
        ("1rqdsL7RE6E", "🔀", "멀티태스킹의 함정 — 多任务 vs 单任务", "16:12", "HSK 3–5"),
        ("-zp8Hi-xONI", "🚄", "중국의 새로운 4대 발명품", "23:04", "HSK 5"),
    ]),
    ("⑥ 관계 — 친구, 말, 가치관", [
        ("MRwLE_3LmmM", "🤝", "네 친구가 곧 네 미래 — 近朱者赤", "15:41", "HSK 3–4"),
        ("ukBxnyM07F0", "⚖️", "논쟁에서 이길까, 관계를 지킬까?", "16:28", "HSK 3–4"),
        ("KtbmTlU9d3M", "🥂", "酒逢知己千杯少 — 진정한 친구와 술 한잔", "13:27", "HSK 4–5"),
        ("DlhLSgjwfVU", "💬", "众口铄金 — 말의 힘과 사이버 폭력", "15:53", "HSK 4–5"),
        ("rQRUXjFpjvE", "👓", "三观 — 왜 우리는 말이 안 통할까?", "14:53", "HSK 4–5"),
    ]),
    ("⑦ 일과 성장", [
        ("k9KCJsU0DKU", "👔", "중국어 면접 완벽 준비", "21:36", "HSK 3–5"),
        ("XCMuBEthVxg", "⏰", "방법 찾기 vs 핑계 대기 — 미루기 습관", "18:37", "HSK 3–4"),
        ("rHyuQctiDZM", "🧭", "노력보다 선택이 중요한 이유", "21:21", "HSK 3–4 (추정)"),
        ("rTOwIJeG7sM", "🚀", "완벽한 타이밍을 기다리지 마세요", "23:38", "HSK 4–5"),
        ("uFvhaBxrs7k", "📈", "마태효과(马太效应)로 정체기 돌파하기", "18:11", "HSK 3–5"),
    ]),
    ("⑧ 인생의 지혜 — 성어와 고전", [
        ("cDwz6q9x9Dg", "🔗", "모든 만남에는 이유가 있다 (인생의 법칙 1)", "18:17", "HSK 4"),
        ("mw4GahbLciQ", "🧩", "모든 일엔 이유가 있다 (인생의 법칙 2)", "18:39", "HSK 4–5"),
        ("diIpII_ceQo", "💧", "水到渠成 — 모든 일에는 때가 있다 (인생의 법칙 3)", "13:05", "HSK 4–5"),
        ("d0Ixh4Wlby4", "🐎", "塞翁失马 — 말을 잃은 것이 행운?", "20:02", "HSK 4–5"),
        ("GnTfG-xJ8Xg", "⛰️", "고생 끝에 낙 — 쉬운 선택이 힘든 삶을 만든다", "16:03", "HSK 4–5"),
    ]),
]

# 명절 특집: 그 명절 직전 월요일
SPECIAL = {
    dt.date(2027, 1, 25): ("QcoJ4jS2slc", "🗓️", "명절 특집 · 중국 젊은이들은 아직도 음력을 쓸까?", "12:33", "HSK 3–5", "춘절 준비"),
    dt.date(2027, 2, 1): ("kVsxl4gbPrw", "🧧", "명절 특집 · 춘절이 중요한 진짜 이유", "15:47", "HSK 3–4", "춘절 2/6"),
    dt.date(2027, 2, 15): ("MJTAYI52T3w", "🏮", "명절 특집 · 원소절(정월대보름)이란?", "15:12", "HSK 3", "원소절 2/20"),
    dt.date(2027, 4, 26): ("cDx55cTKPUs", "🏖️", "명절 특집 · 중국인의 노동절 연휴", "16:33", "HSK 3–4", "노동절 5/1"),
    dt.date(2027, 6, 7): ("4KGh4HNyMJ8", "🐉", "명절 특집 · 단오절의 역사와 풍습", "15:35", "HSK 3–4", "단오 6/9"),
    dt.date(2027, 8, 2): ("RkXQm-g65L0", "🌌", "명절 특집 · 칠석 로맨스와 신조어", "19:58", "HSK 3–4 (추정)", "칠석 8/8"),
}

assert START.weekday() == 0 and all(k.weekday() == 0 for k in SPECIAL)
queue = [(ui, e) for ui, (_, eps) in enumerate(UNITS) for e in eps]
stages = [{"title": t, "weeks": []} for t, _ in UNITS]
d, week, cur_unit = START, 1, 0
while queue or any(k >= d for k in SPECIAL):
    if d in SPECIAL:
        yt, em, title, dur, lv, tip = SPECIAL[d]
        stages[cur_unit]["weeks"].append({"week": week, "date": d.isoformat(), "youtube": yt, "emoji": em,
                                          "title": title, "duration": dur, "level": lv, "tip": tip})
    else:
        cur_unit, (yt, em, title, dur, lv) = queue.pop(0)
        stages[cur_unit]["weeks"].append({"week": week, "date": d.isoformat(), "youtube": yt, "emoji": em,
                                          "title": title, "duration": dur, "level": lv, "tip": lv})
    d += dt.timedelta(days=7)
    week += 1

plan = {
    "title": "시즌 2 · 주제로 이야기하는 중국어 (HSK 3급 이상)",
    "source": "Chinese Daily Podcast (YouTube) · HSK 3급 이상 46편",
    "sourceUrl": "https://www.youtube.com/@ChineseDailyPodcast",
    "playlist": "https://www.youtube.com/@ChineseDailyPodcast/videos",
    "playlistLabel": "▶ Chinese Daily Podcast 채널 전체 보기",
    "start": START.isoformat(),
    "note": "매주 월요일 오후 7시부터 2시간, 한 편씩 주제별 8단원을 차례로 듣고 함께 이야기해요. 명절이 있는 주에는 그 명절 이야기를 하는 특집 편을 넣었어요. "
            "레벨은 채널 표기를 따랐고, '추정'은 채널에 레벨 표기가 없어 내용으로 짐작한 거예요. 모임 날짜는 사정에 따라 바뀔 수 있어요.",
    "stages": stages,
}
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(root, "plan.json"), "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=2)
    f.write("\n")
n = sum(len(s["weeks"]) for s in stages)
print(n, "weeks,", START, "→", d - dt.timedelta(days=7))
for s in stages:
    print(s["title"], [(w["week"], w["date"][5:]) for w in s["weeks"]])
