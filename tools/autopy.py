"""교재에 새로 쓰는 문장(토론 질문 등)의 글자별 병음을 자동으로 만들어요 (pypinyin).
不·一 성조 변화, 자주 쓰는 경성, 个(ge), 嗯(èn)을 고쳐요. 만든 뒤에는 꼭 눈으로 확인하세요.
FIX에 "단어": "병음 병음" 을 넣으면 그 단어는 그대로 써요.
"""
import re
from pypinyin import pinyin, Style

NEU = {'衣服': 'fu', '眼睛': 'jing', '时候': 'hou', '朋友': 'you', '谢谢': 'xie', '东西': 'xi', '便宜': 'yi',
       '喜欢': 'huan', '知道': 'dao', '漂亮': 'liang', '舒服': 'fu', '麻烦': 'fan', '热闹': 'nao', '意思': 'si',
       '事情': 'qing', '认识': 'shi', '告诉': 'su', '地方': 'fang', '关系': 'xi', '消息': 'xi', '打算': 'suan',
       '清楚': 'chu', '明白': 'bai', '名字': 'zi', '孩子': 'zi', '样子': 'zi', '盒子': 'zi', '杯子': 'zi',
       '学生': 'sheng', '休息': 'xi', '客气': 'qi', '主意': 'yi', '部分': 'fen', '好处': 'chu', '坏处': 'chu',
       '我们': 'men', '你们': 'men', '他们': 'men', '咱们': 'men', '人们': 'men', '怎么': 'me', '什么': 'me',
       '这么': 'me', '那么': 'me', '觉得': 'de', '起来': 'lai', '出来': 'lai', '回来': 'lai', '下来': 'lai',
       '出去': 'qu', '回去': 'qu', '看看': 'kan', '试试': 'shi', '想想': 'xiang', '这个': 'ge', '那个': 'ge',
       '哪个': 'ge', '一个': 'ge', '两个': 'ge', '几个': 'ge', '每个': 'ge', '商量': 'liang', '收拾': 'shi'}
FIX = {'李明': 'Lǐ Míng', '王雨': 'Wáng Yǔ', '淘宝': 'Táobǎo', '京东': 'Jīngdōng', '韩国': 'Hánguó', '中国': 'Zhōngguó',
       '为了': 'wèi le', '还是': 'hái shi', '还有': 'hái yǒu', '还会': 'hái huì', '都会': 'dōu huì', '一样': 'yí yàng',
       '得到': 'dé dào', '长期': 'cháng qī', '只要': 'zhǐ yào', '只有': 'zhǐ yǒu', '一定': 'yí dìng', '一下': 'yí xià',
       '一起': 'yì qǐ', '一点儿': 'yì diǎnr', '哪儿': 'nǎr', '这儿': 'zhèr', '那儿': 'nàr', '一直': 'yì zhí',
       '酷澎': 'Kù péng', '网购': 'wǎng gòu', '实体店': 'shí tǐ diàn', '嗯': 'èn', '差不多': 'chà bu duō', '当然': 'dāng rán',
       '说得': 'shuō de', '到得': 'dào de', '长时间': 'cháng shí jiān', '多长': 'duō cháng', '之一': 'zhī yī', '照片': 'zhào piàn',
       '有点儿': 'yǒu diǎnr', '点儿': 'diǎnr', '一会儿': 'yí huìr', '玩儿': 'wánr'}
HAN = re.compile(r"[\u4e00-\u9fff]")
PUN = {'，': ',', '。': '.', '？': '?', '！': '!', '、': ',', '：': ':', '；': ';', '“': '"', '”': '"', '…': '…', '（': '(', '）': ')', '《': '"', '》': '"', '/': '/'}


def tone(s):
    for c, t in (('āēīōūǖ', 1), ('áéíóúǘ', 2), ('ǎěǐǒǔǚ', 3), ('àèìòùǜ', 4)):
        if any(ch in s for ch in c): return t
    return 5


def syl(zh):
    """한자마다 음절 하나 (한자 아닌 글자는 None)"""
    out = [None] * len(zh)
    fixed = set()
    i = 0
    while i < len(zh):
        hit = next((w for w in sorted(FIX, key=len, reverse=True) if zh.startswith(w, i)), None)
        if hit:
            ps = FIX[hit].split()
            if len(ps) != len(HAN.findall(hit)):  # 붙여 쓴 병음(Táobǎo)은 글자 수만큼 나눠요
                from ruby import sylls
                ps = [y for w in FIX[hit].split() for y in sylls(w)]
            for k, p in enumerate(ps): out[i + k] = p; fixed.add(i + k)
            i += len(hit)
            continue
        i += 1
    # 나머지는 pypinyin (문장 단위로 문맥을 보게)
    chunk = [(k, c) for k, c in enumerate(zh) if HAN.match(c) and out[k] is None]
    if chunk:
        auto = pinyin(zh, style=Style.TONE, errors=lambda x: [None] * len(x))
        flat = [a[0] for a in auto]
        # pinyin()은 한자 아닌 연속 글자를 한 덩어리로 줄 수 있어 위치를 다시 맞춰요
        hz = [k for k, c in enumerate(zh) if HAN.match(c)]
        hp = [p for p in flat if p and re.search(r"[a-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜü]", p)]
        if len(hp) == len(hz):
            for k, p in zip(hz, hp):
                if out[k] is None: out[k] = p
    # 경성
    for k in range(len(zh) - 1):
        w = zh[k:k + 2]
        if w in NEU and out[k + 1] and w not in FIX: out[k + 1] = NEU[w]
    for k, c in enumerate(zh):
        if c == '个' and out[k] == 'gè' and not (k + 1 < len(zh) and zh[k + 1] in '人子性'): out[k] = 'ge'
    # 不 · 一 성조 변화
    nxt = lambda k: next((out[j] for j in range(k + 1, len(zh)) if HAN.match(zh[j])), None) if k + 1 < len(zh) and HAN.match(zh[k + 1]) else None
    for k, c in enumerate(zh):
        n = nxt(k)
        if k in fixed: continue
        if c == '不' and out[k] in ('bù', 'bú'):
            out[k] = 'bú' if n and tone(n) == 4 else 'bù'
        if c == '一' and out[k] in ('yī', 'yí', 'yì') and n and zh[k - 1:k] not in '第十' and zh[k + 1] not in '月日号':
            if (zh[k - 1:k] and zh[k - 1] == zh[k + 1:k + 2]): out[k] = 'yi'  # 看一看
            else: out[k] = 'yí' if tone(n) in (4, 5) else 'yì'
    return out


def py(zh):
    ss = syl(zh)
    s, cap, q = '', True, 0
    for c, p in zip(zh, ss):
        if HAN.match(c) and p == 'r' and s and s[-1].isalpha():
            s += 'r'  # 儿화는 앞 음절에 붙여요 (diǎnr)
        elif HAN.match(c) and p:
            if cap: p = p[0].upper() + p[1:]; cap = False
            s += (' ' if s and s[-1] not in '("' or (s.endswith('"') and q % 2 == 0) else '') + p
        elif c in '“”"':
            q += 1
            s += ((' ' if s and s[-1] not in ' (' else '') + '"') if q % 2 else '"'
        elif c in PUN:
            s += PUN[c]
            if PUN[c] in '.?!': cap = True
        elif c.strip() and not HAN.match(c):
            s += c
            cap = False
    return re.sub(r'\s+', ' ', s).strip()


if __name__ == "__main__":
    import sys
    for z in sys.argv[1:]: print(z, '|', py(z))
