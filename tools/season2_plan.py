# 시즌 2 진행표 만들기: Chinese Daily Podcast HSK 3급 이상 중 누구나 이야기할 수 있는 일반 주제 40편, 7단원
# (중국 음식·예절·명절·중의학처럼 중국에 치우친 주제는 2026-12-20 사용자 요청으로 뺐어요)
# 실행: python3 tools/season2_plan.py  → plan.json
# 단원 순서대로 매주 월요일에 놓아요. 쉬는 주가 생기면 SKIP에 날짜를 넣으면 그 뒤가 한 주씩 밀려요.
import json, datetime as dt, os

START = dt.date(2026, 12, 28)  # 시즌 2 첫 토론 모임 (월, 오후 7~9시). 12/21은 준비 모임(meetings.json)
SKIP = set()  # 예: {dt.date(2027, 2, 8)} (설 연휴)

# (youtube, emoji, 제목, 길이, 레벨)
UNITS = [
    ("① 数字时代的日常", [
        ("y5tLbhBE3hU", "🛒", "网上购物还是去商店？你会怎么选？", "14:24", "HSK 3–4"),
        ("Q1FO6dr5T_Y", "📱", "社交媒体是好还是坏？", "14:51", "HSK 3–4"),
        ("z2YGfpZXPMk", "🎞️", "为什么总是不能专心？短视频上瘾", "14:23", "HSK 3–5"),
        ("1rqdsL7RE6E", "🔀", "多任务的陷阱——多任务 vs 单任务", "16:12", "HSK 3–5"),
        ("xdULRJN_RZM", "🪑", "独处的神秘力量", "11:07", "HSK 3–4"),
    ]),
    ("② 身体与休息", [
        ("0KnmTAOMl9E", "🍳", "一整天精力充沛的秘诀——早餐", "17:54", "HSK 3–4"),
        ("wZDej3Logc4", "🥢", "慢慢吃！吃饭速度与健康", "14:28", "HSK 3–4"),
        ("gaNfE8BTI_U", "😴", "为什么越睡越累？什么是真正的休息", "16:49", "HSK 4–5"),
        ("JUM04yRkIS0", "🌙", "好睡眠与缓解压力——房宽万间，卧榻三尺", "15:09", "HSK 3–5"),
        ("uRzkyLtEFcQ", "🔋", "什么是真正的知足？走出职业倦怠", "14:17", "HSK 4–5"),
    ]),
    ("③ 生活节奏与简单生活", [
        ("ZNUbLhGqwwg", "🔁", "走出重复的日常——活在当下", "10:45", "HSK 3–4 （估计）"),
        ("axmAzYilZKA", "🐢", "快生活 vs 慢生活", "19:34", "HSK 3–4"),
        ("IKk8YoY4Wl8", "🏡", "离开城市去乡下？慢生活", "17:04", "HSK 3–4"),
        ("_oeqqZRVfG8", "📦", "用断舍离改变生活", "18:02", "HSK 3–4"),
        ("vhsPRlbzaac", "🛌", "躺平——是放弃，还是新的觉醒？", "12:47", "HSK 3–4"),
    ]),
    ("④ 长大成人——我和家人", [
        ("MZbnUUWtZv4", "🌱", "我真的变了吗？长大成人的那些瞬间", "19:59", "HSK 3–4"),
        ("468fViDwrlE", "👪", "是孝顺，还是盲从？父母的期待与我的选择", "16:35", "HSK 3–4"),
        ("I_F3zDPap6o", "💍", "代沟与催婚", "17:05", "HSK 4–5"),
    ]),
    ("⑤ 人际关系——朋友、语言、三观", [
        ("MRwLE_3LmmM", "🤝", "你的朋友，就是你的未来", "15:41", "HSK 3–4"),
        ("ukBxnyM07F0", "⚖️", "要赢得争论，还是要保住关系？", "16:28", "HSK 3–4"),
        ("HsSxcmLyqx4", "🤫", "话越少，运气越好？沉默的力量", "18:23", "HSK 3–4 （估计）"),
        ("KtbmTlU9d3M", "🥂", "真正的朋友与一杯酒——酒逢知己千杯少", "13:27", "HSK 4–5"),
        ("DlhLSgjwfVU", "💬", "语言的力量与网络暴力——众口铄金", "15:53", "HSK 4–5"),
        ("rQRUXjFpjvE", "👓", "为什么我们聊不到一起？谈谈三观", "14:53", "HSK 4–5"),
    ]),
    ("⑥ 工作与成长", [
        ("k9KCJsU0DKU", "👔", "怎样在面试中好好表现", "21:36", "HSK 3–5"),
        ("XCMuBEthVxg", "⏰", "找方法 vs 找借口——拖延的习惯", "18:37", "HSK 3–4"),
        ("rHyuQctiDZM", "🧭", "为什么选择比努力更重要", "21:21", "HSK 3–4 （估计）"),
        ("SG-DrJMd3Pc", "🍀", "成功靠运气，还是靠努力？", "16:38", "HSK 3–4"),
        ("rTOwIJeG7sM", "🚀", "不要等待完美的时机", "23:38", "HSK 4–5"),
        ("UKUY_0HSRE8", "🧗", "为什么越坚持越想放弃？走出低谷", "16:44", "HSK 4–5"),
        ("uFvhaBxrs7k", "📈", "用马太效应突破瓶颈期", "18:11", "HSK 3–5"),
    ]),
    ("⑦ 幸福与人生智慧", [
        ("pRNHDkGbgGE", "☀️", "从焦虑到幸福——寻找小确幸", "19:59", "HSK 3+"),
        ("0WsXRQFkY4s", "😊", "关于幸福的故事", "16:58", "HSK 3+"),
        ("GlB6jmjjem8", "🌾", "人生平平淡淡，怎么办？", "10:59", "HSK 3+"),
        ("Vpt3C2LEuSY", "🌫️", "当未来不确定的时候", "12:49", "HSK 3–4 （估计）"),
        ("cDwz6q9x9Dg", "🔗", "每一次相遇都有原因（人生法则 1）", "18:17", "HSK 4"),
        ("mw4GahbLciQ", "🧩", "每件事都有它的原因（人生法则 2）", "18:39", "HSK 4–5"),
        ("diIpII_ceQo", "💧", "凡事都有它的时机——水到渠成（人生法则 3）", "13:05", "HSK 4–5"),
        ("d0Ixh4Wlby4", "🐎", "丢了马是福气吗？——塞翁失马", "20:02", "HSK 4–5"),
        ("GnTfG-xJ8Xg", "⛰️", "先苦后甜——容易的选择带来艰难的人生", "16:03", "HSK 4–5"),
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
    "title": "第2季 · 用中文聊话题（HSK 3级以上）",
    "source": f"Chinese Daily Podcast（YouTube）· HSK 3级以上 {n} 集",
    "sourceUrl": "https://www.youtube.com/@ChineseDailyPodcast",
    "playlist": "https://www.youtube.com/@ChineseDailyPodcast/videos",
    "playlistLabel": "▶ 查看 Chinese Daily Podcast 全部视频",
    "start": START.isoformat(),
    "note": f"每周一晚上7点开始，用两个小时学一集、聊一集：前半部分复习视频里的生词和课文，后半部分自由讨论。我们选了 {n} 个人人都能结合自己经历来聊的日常话题，分成 {len(UNITS)} 个单元。"
            "级别以频道标注为准；写着“估计”的，是频道没有标注、我们根据内容判断的。聚会日期可能会根据情况调整。",
    "stages": stages,
}
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(root, "plan.json"), "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(n, "weeks,", START, "→", stages[-1]["weeks"][-1]["date"])
for s in stages:
    print(s["title"], [(w["week"], w["date"][5:]) for w in s["weeks"]])
