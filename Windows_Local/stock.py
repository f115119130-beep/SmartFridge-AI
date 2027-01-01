import re, unicodedata
from unit_converter import measure, name_of
from assistant_core import clean

NUM = r"(?:\d+(?:\.\d+)?|[零〇一二兩三四五六七八九十百千]+(?:點[零〇一二三四五六七八九]+)?|半)"
UNIT = r"(?:公斤|公克|毫升|公升|kg|ml|g|l|顆|瓶|斤|包|袋|盒|份|塊|根|條|片|杯|把|罐|個|克|隻|尾|支|碗|棵|瓣|串|袋|箱)"
Q = rf"({NUM})({UNIT})"
FOOD = r"([\u3400-\u9fffA-Za-z]{1,16})"


def number(x):
    if x == "半":
        return 0.5
    if x[0].isdigit():
        return float(x)
    x = x.replace("兩", "二").replace("〇", "零")
    digs = "零一二三四五六七八九"
    whole, _, frac = x.partition("點")
    v = last = 0
    for ch in whole:
        if ch in digs:
            last = last * 10 + digs.index(ch)
        else:
            v += (last or 1) * {"十": 10, "百": 100, "千": 1000}[ch]
            last = 0
    return v + last + float("0." + "".join(str(digs.index(t)) for t in frac))


def unit(x):
    return {"kg": "公斤", "ml": "毫升", "g": "公克", "克": "公克"}.get(x.lower(), x)


def parse(raw, items, pending):
    t = re.sub(r"\s+", "", unicodedata.normalize("NFKC", clean(raw))).strip("。!?,")
    t = t.replace("...", "").replace("…", "").replace(",嗯,", ",")
    t = re.sub(
        r"^(?:小冰,?)?(?:麻煩你|請問|請|幫我|替我|請幫我|我想要|我想|我要)*", "", t
    )
    if re.fullmatch(
        r"(?:查看|檢查|看看|查詢|查|打開|看一下|顯示|列出|看|看一下我)?(?:我|我的)?(?:目前|現在|全部|所有)?(?:冰箱|庫存|食材庫存|冰箱庫存|庫存清單|庫存工具|我的冰箱)(?:裡面|內|裡|中)?(?:目前|現在)?(?:還有什麼|有什麼|有哪些|還有哪些|還剩什麼|有多少|剩下什麼|剩什麼|有啥)?(?:食材|東西|庫存)?(?:呢|嗎)?",
        t,
    ):
        return "查詢", ""
    t = re.sub(r"^(?:現在|目前)?(?:冰箱裡面|冰箱裡|冰箱內|庫存中)", "", t)
    m = re.fullmatch(
        r"(?:查詢|查|查看|還剩多少|還有多少|有多少|剩多少|有沒有)(.{1,16}?)(?:的庫存|庫存|嗎|呢)?",
        t,
    ) or re.fullmatch(
        r"(.{1,16}?)(?:的庫存|還剩多少|還有多少|剩幾顆|有多少|還有嗎|剩多少)(?:呢)?", t
    )
    if m and not re.search("料理|推薦|食譜|怎麼|能煮|可以|缺少", t):
        return "查詢", m[1]
    if t in ("新增食材", "新增", "加入食材", "入庫", "補貨"):
        return "提示", "請輸入食材和數量，例如「新增三顆雞蛋、兩瓶牛奶」。"
    if t in ("扣除食材", "扣除", "扣掉", "用掉食材", "減少食材"):
        return "提示", "請輸入用量，例如「用掉兩顆雞蛋」。"
    if t in ("修改庫存", "修改數量", "修改食材", "更新庫存", "刪除食材", "移除食材"):
        return "提示", "例如「雞蛋改成五顆」或「移除牛奶」。"
    m = re.fullmatch(
        r"(?:把)?"
        + FOOD
        + r"?(?:改為|改成|改到|調成|修正為|調整為)"
        + Q
        + r"(?:的)?"
        + FOOD
        + r"?",
        t,
    )
    if m:
        name = m[1] or m[4]
        name = name_of(name)
        u, q = measure(unit(m[3]), number(m[2]))
        if pending:
            rows = [dict(x) for x in pending["changes"]]
            cand = [
                x for x in rows if (not name or x["name"] == name) and x["unit"] == u
            ]
            if len(cand) != 1:
                return "提示", "請指定待確認的食材並沿用原單位，或先取消變更。"
            cand[0]["delta"] = q if cand[0]["delta"] > 0 else -q
            return "提案", rows
        targets = [x for x in items if x["name"] == name and x["unit"] == u]
        if not targets:
            return "提示", "查不到該食材或單位不同，請先查看冰箱。"
        diff = round(q - targets[0]["qty"], 3)
        if not diff:
            return "提示", "數量相同，無須變更。"
        return "提案", [dict(name=name, unit=u, delta=diff)]
    m = re.fullmatch(r"(?:移除|刪除|清掉)(?:全部的?)?(" + FOOD + r")", t)
    if m:
        rows = [
            dict(name=x["name"], unit=x["unit"], delta=-x["qty"])
            for x in items
            if x["name"] == name_of(m[1])
        ]
        return ("提案", rows) if rows else ("提示", "庫存中沒有「" + m[1] + "」。")
    t = re.sub(r"^(?:我|今天|剛剛|剛才|剛|煮飯|那個|,|嗯|幫我)+", "", t)
    m = re.fullmatch(
        r"(新增|買了|加入|加一下|買|入庫|放入|加|用掉|煮掉|扣除|扣掉|吃掉|用了|喝掉|減少)(?:了)?(.+)",
        t,
    )
    if not m:
        return None
    sign = (
        1
        if m[1] in ("新增", "買了", "加入", "加一下", "買", "入庫", "放入", "加")
        else -1
    )
    body = m[2].strip(",")
    correction = re.fullmatch(Q + r"的?" + FOOD + r",?(?:欸|誒|哎)?不對,?是?" + Q, body)
    if correction:
        body = correction[4] + correction[5] + correction[3]
    rows = []
    for part in re.split(r"(?:、|,|還有|以及|跟|和)+", body):
        a = re.fullmatch(Q + "的?" + FOOD, part)
        r = re.fullmatch(FOOD + Q, part)
        if a:
            n, num, u = a[3], a[1], a[2]
        elif r:
            n, num, u = r[1], r[2], r[3]
        else:
            return None
        if re.search(
            "改|不對|扣掉|用掉|冰箱|冷藏|冷凍|再|幫我|可以|怎麼|推薦|[0-9]", n
        ):
            return None
        rows.append(dict(name=n, unit=unit(u), delta=sign * number(num)))
    return "提案", rows
