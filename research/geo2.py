import json, urllib.request, urllib.parse, time, os
qs = """青岛市 青岛 栈桥 崂山 即墨区 胶州市 黄岛区 市南区 李沧区 烟台 威海 蓬莱 荣成 文登 龙口 莱州 潍坊 淄博 济南
临沂 日照 连云港 徐州 南京 无锡 苏州 常州 上海 杭州 宁波 温州 台州 福州 厦门 泉州 漳州 莆田 长乐 晋江
石狮 惠安 安溪 龙海 漳浦 云霄 平潭 福清 连江 永泰 金门 马祖 台北 新北 基隆 桃园 新竹 苗栗 台中 彰化
南投 日月潭 嘉义 台南 高雄 屏东 台东 花莲 宜兰 澎湖 淡水 士林 香港 澳门 澳门半岛 广州 深圳 汕头 潮州 揭阳
汕尾 珠海 中山 东莞 佛山 惠州 江门 湛江 梅州 海口 三亚 台北101 故宫博物院 天安门 长城 颐和园 泰山 黄山 西湖
东方明珠 外滩 布达拉宫 兵马俑 张家界 桂林 丽江 武夷山 鼓浪屿 日光岩 普陀山 三亚湾
白宫 国会山 最高法院 自由女神像 埃菲尔铁塔 卢浮宫 大本钟 伦敦塔桥 罗马斗兽场 比萨斜塔
金字塔 泰姬陵 悉尼歌剧院 尼亚加拉瀑布 多伦多电视塔 斯坦利公园 皇家山 班夫 温哥华港 哈利法克斯
唐人街 温哥华唐人街 多伦多唐人街 蒙特利尔唐人街 香港仔 铜锣湾 中环 九龙 尖沙咀
富士山 东京塔 首尔塔 新加坡鱼尾狮 曼谷 吉隆坡双子塔 圣彼得大教堂 克里姆林宫 红场""".split()
out = {}
if os.path.exists('geoplaces.json'): out = json.load(open('geoplaces.json'))
for q in qs:
    if q in out: continue
    url = "https://photon.komoot.io/api/?" + urllib.parse.urlencode({"q": q, "limit": 1})
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            j = json.load(r)
        f = j["features"][0]
        lon, lat = f["geometry"]["coordinates"]
        p = f["properties"]
        out[q] = [round(lat, 6), round(lon, 6), p.get("name"), p.get("state") or p.get("country")]
    except Exception as e:
        out[q] = None
    time.sleep(0.15)
json.dump(out, open('geoplaces.json', 'w'), ensure_ascii=False, indent=1)
print(len(out), 'queries;', sum(1 for v in out.values() if v), 'resolved')
