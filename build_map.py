"""Build the self-contained Shanghai map using only the Python standard library."""
import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROUTES = {
    "A": {"name": "老城厢与外滩", "color": "#a33331",
          "summary": "从上海城市史走到浦江边",
          "transit": "人民广场站入场。南京东路、外滩、豫园之间步行，豫园站可乘10/14号线。先看园林也可从豫园站倒着走。"},
    "B": {"name": "苏州河、虹口与杨浦", "color": "#624499",
          "summary": "滨河街巷、近代建筑与高校商圈",
          "transit": "苏州河西段从13号线江宁路站接莫干山路，虹口段可用10/12号线，再从四川北路站乘10号线接江湾体育场和五角场。"},
    "C": {"name": "里弄与梧桐街区", "color": "#9e540d",
          "summary": "石库门、洋房、音乐与街边商店",
          "transit": "新天地段从10/13号线一大会址·新天地站出发，沿线还可用9号线打浦桥、1/10/12号线陕西南路等站。愚园路可单独走，从2号线中山公园站沿街走到江苏路站。"},
    "D": {"name": "七宝、徐家汇与西岸", "color": "#157449",
          "summary": "从水乡老街、古寺走到工业滨江",
          "transit": "七宝与徐家汇由9号线连接，徐家汇乘11号线可到龙华、云锦路。西岸从北段向南逛，云锦路还能跨江到前滩。"},
    "E": {"name": "浦东新城与陆家嘴", "color": "#086882",
          "summary": "公园、博物馆与摩天楼",
          "transit": "世纪公园—科技馆—上博东馆可步行。2号线上海科技馆站接陆家嘴，也可从陆家嘴乘2号线回世纪大道。"}
}
VISITED = {"A05", "A11", "A12", "E10", "E11"}
MAP_ONLY = VISITED | {
    "A04", "B01", "B02", "B05", "B07", "B09", "B12", "B13", "B14", "C02", "C05", "C12", "C16",
    "D05", "D06", "D07", "D08", "D09", "D10", "D11", "E02", "E12", "E13",
}
DAYS = [
    {"name": "上博东馆、陆家嘴与南京路西段",
     "summary": "从住处附近出发，10:00逛上博东馆，再去陆家嘴，登高挑一座。下午从陆家嘴乘2号线到人民广场，步行逛人民公园和还没走过的南京东路西段。到河南中路就上地铁回浦东。",
     "highlights": ["E03", "E04", "E06", "A13", "A03"],
     "closed_stops": ["E08"],
     "stops": [
         ["E01", "从住处前往上海科技馆站，从世纪公园1号门入园。出门早可以散步，想赶10:00开馆可直接去上博东馆。"],
         ["E03", "从世纪公园1号门附近步行到丁香路一侧地下1层东门。散客带有效证件原件，10:00开馆。"],
         ["E05", "回上海科技馆站乘2号线到陆家嘴站，再步行到中心绿地。"],
         ["E04", "从绿地向南走到上海中心。"],
         ["E06", "从上海中心沿人行连廊走向陆家嘴环形天桥。"],
         ["E07", "由环形天桥步行到东方明珠。登高可和上海中心选其一。"],
         ["E08", "从东方明珠向江边走。美术馆临时闭馆，可继续沿公共滨江步道走。"],
         ["E09", "沿美术馆南侧到滨江步道。若坐轮渡时已走过这段，可从东方明珠直接回陆家嘴站。"],
         ["A13", "回陆家嘴站，乘2号线两站到人民广场，从南京西路一侧进人民公园，可拍树影和池边倒影。"],
         ["A02", "公园旁边就是规划馆。想看城市沙盘再进馆，需预约且16:00停入。"],
         ["A03", "从人民广场北侧的西藏中路口向东，经世纪广场到河南中路。返程可从南京东路站坐2号线。"]
     ]},
    {"name": "豫园、南昌路与北外滩",
     "summary": "上午豫园、九曲桥、城隍庙，午饭后看上海市历史博物馆。下午从陕西南路6号口沿南昌路向东，再逛思南路、复兴公园，顺路可走新天地的石库门街巷。傍晚去北外滩，江边、白玉兰广场和虹口老街可按光线和体力取舍。",
     "highlights": ["A06", "A07", "A08", "A01", "C21", "C03", "B06"],
     "optional_stops": ["A09", "A10", "A13", "C06", "C04", "C01", "B15", "B03", "B16", "B04",
                        "B18", "B19", "B08", "B17", "B11", "B10"],
     "stops": [
         ["A06", "从世纪大道站乘2号线到陆家嘴，换14号线一站到豫园。园林09:00开放，16:00停入。"],
         ["A07", "出园后步行到豫园商城和九曲桥。"],
         ["A08", "沿豫园商城走到相邻的城隍庙，逛完在老城厢吃午饭。"],
         ["A09", "对老城厢和江边的交界感兴趣，可沿方浜中路向东走一趟。想把光线留给南昌路就直接去历史馆。"],
         ["A10", "十六铺南段沿江可向北接十六铺码头。已走过江边的话，从豫园站出发去历史馆即可。"],
         ["A01", "午饭后从豫园乘14号线到大世界，步行到南京西路325号。上海市历史博物馆免费免预约，16:00停入。"],
         ["A13", "出历史馆就是人民公园，沿池边树荫走几步再进人民广场站，周一走过可以跳过。"],
         ["C06", "人民广场站乘1号线两站到陕西南路。想看沿街立面和橱窗，出站先走一小段淮海中路。"],
         ["C21", "从陕西南路站6号口出，沿南昌路向东，经瑞金二路、思南路到雁荡路。逛小店、看门头，边走边选。"],
         ["C03", "南昌路到雁荡路后，从公园北侧入园。想去思南路，可穿公园从南侧出来。"],
         ["C04", "沿思南路过复兴中路看成排洋房，再沿复兴中路往东。"],
         ["C01", "从思南路沿复兴中路向东，走到新天地南里，想多逛可沿太仓路看看北里的石库门街巷。逛完从一大会址·新天地站乘10号线去天潼路。"],
         ["B15", "若还有天光，10号线到天潼路后出站，从福建路桥附近接北苏州路，沿河向东。想直达江边可在天潼路换12号线。"],
         ["B03", "沿北苏州路到四川路桥，只看邮政大楼外立面，馆内16:00停入。"],
         ["B16", "沿河北岸到乍浦路桥。朝西能拍邮政大楼钟楼，也可以就在河边看。"],
         ["B04", "沿河北岸往东到外白渡桥北端再接滨江。外滩一带已走过，想省脚程直接到国客中心。"],
         ["B06", "一大会址·新天地乘10号线到天潼路换12号线，一站到国际客运中心。江边约16:52日落，想看亮灯可晚一点来。"],
         ["B18", "从国客中心滨江向北过东大名路，去白玉兰广场短逛、吃饭或歇脚，里面可接地铁站。"],
         ["B19", "想登高可在白玉兰广场LG1按场购票。今晚只想看江景，楼下滨江已能正对陆家嘴。"],
         ["B08", "从国际客运中心沿新建路往北，再往溧阳路走。想拍坡道和廊桥，宜趁天还亮时到。"],
         ["B17", "去虹口老街可从海伦路站步行到山阴路和甜爱路附近。主要看红砖门头和住宅外观，天暗后走一小段即可。"],
         ["B11", "从山阴路北端接到鲁迅公园，冬季21:00关园。全程可按余力取舍。"],
         ["B10", "从山阴路南段接多伦路、四川北路，在这一带吃晚饭。江边逛够了也可直接来吃。"]
     ]},
    {"name": "愚园路、武康安福与衡复街巷",
     "summary": "上午愚园路。午后可从江苏路坐一站地铁到交通大学，从武康大楼沿武康路往北拐安福路。沿途的五原、延庆、富民、东湖、新乐是一串相邻小街。也可挑永嘉、太原、永康、襄阳南路一带走几条，最后去长乐路吃饭。",
     "highlights": ["C13", "C15", "C08", "C09", "C10", "C19"],
     "optional_stops": ["C18", "C17", "C35", "C36", "C37", "C38", "C39", "C20", "C40", "C11",
                        "C22", "C23", "C24", "C25", "C26", "C33", "C07", "C31", "C30",
                        "C27", "C29", "C28", "C32", "C06", "C21", "C03", "C04"],
     "stops": [
         ["C13", "从世纪大道站乘2号线到中山公园站，8号口出，沿愚园路向东走。"],
         ["C14", "沿愚园路向东到1088弄48号，看公共市集、弄口和沿街橱窗。"],
         ["C15", "继续往江苏路方向走，到1032弄看岐山村门头和街边洋房外观。"],
         ["C18", "想多走可经安西路和延安西路到上生·新所。想把脚程留在武康路就从江苏路坐地铁。"],
         ["C17", "从上生·新所沿番禺路往南到新华路，顺着梧桐街景向东拍211弄与329弄门头。"],
         ["C08", "按截图的走法，从江苏路站乘11号线一站到交通大学，7号口出到武康大楼。由新华路过来则沿淮海西路直接走。"],
         ["C35", "武康大楼对面偏东是宋庆龄故居。想进馆，先在馆方微信小程序购票。"],
         ["C36", "武康路南段可看黄兴旧居、原意大利总领事官邸和上影演员剧团的沿街外观。"],
         ["C09", "沿武康路向北走。想拍建筑细节，可以在沿途几个门牌处放慢。"],
         ["C37", "湖南路口一带可从街边看湖南别墅和密丹公寓的门头。"],
         ["C20", "爱看住家街景，可从武康路拐进湖南路或复兴西路，到永福路一带再决定怎么接。"],
         ["C38", "沿武康路过复兴西路，顺路看210号塔楼式阳台和113号巴金故居的门牌。巴金故居只按外观安排。"],
         ["C39", "到武康路靠安福路这一段，看颜福庆、唐绍仪与莫觞清旧居的临街外观，再拐安福路。"],
         ["C10", "从武康路左近路口沿安福路向东。人多时走五原路和延庆路也能继续向东。"],
         ["C40", "沿安福路经过话剧艺术中心。看外立面可以路过，有特别想看的剧再查排期。"],
         ["C11", "逛到安福路东侧想去静安寺，可沿常熟路向北。平日17:00关门，或留时间多走梧桐街巷。"],
         ["C22", "五原路西端接武康路，经乌鲁木齐中路走到常熟路，顺路看张乐平旧居临街一带。"],
         ["C23", "五原路到常熟路后往北一点，沿延庆路东行到富民路。"],
         ["C24", "只需走长乐路路口附近短短一段，可以从延庆路接过去。"],
         ["C25", "从延庆路东端接东湖路，逛街可转新乐路，想看汾阳路就继续向南到淮海中路。"],
         ["C26", "从东湖路向东到陕西南路，逛沿街小店、看小街和洋房交界，然后往茂名南路和长乐路走。"],
         ["C33", "如果从湖南路或复兴西路接淮海中路，宝庆路口可顺手走一段。宝庆到徐家汇的完整走法已放到周四。"],
         ["C07", "从宝庆路东侧进复兴中路，可以路过黑石公寓。"],
         ["C31", "黑石公寓东侧的汾阳路，适合拍围墙、花园住宅和音乐学院一带。"],
         ["C30", "从汾阳路向南接太原路，走到永康路或永嘉路，沿途看临街住宅。"],
         ["C27", "太原路转入永嘉路，走太原路到襄阳南路一段即可。"],
         ["C29", "从永嘉路北拐一个街口，沿永康路朝襄阳南路走。"],
         ["C28", "从永康路口沿襄阳南路向北，连续接复兴中路、南昌路、淮海中路，去哪一条都能临时决定。"],
         ["C32", "走襄阳南路路口到陕西南路这段可接淮海，还想往东走也能继续到思南路。"],
         ["C06", "沿襄阳南路向北接淮海中路，逛到陕西南路一带后可去长乐路吃饭。"],
         ["C21", "周二还没走够，可以从襄阳南路往东走南昌路，或只走陕西南路附近一小段。"],
         ["C03", "走到南昌路东端有空，可在复兴公园走一圈。"],
         ["C04", "从公园南侧接思南路看洋房；饭点将近可从这里直接往茂名路走。"],
         ["C19", "从东湖路、新乐路可直接往长乐路走；从思南路则经瑞金二路向西北。帅帅家常菜在长乐路175-4号。"]
     ]},
    {"name": "宝庆路、衡山路与徐家汇半日",
     "summary": "上午半天，可从淮海中路与宝庆路口沿宝庆、衡山往徐家汇走约2公里，这一路看梧桐、老洋房和街角。到徐家汇看书院与天主堂，有余裕再走光启公园。时间紧从衡山路站接后半段，或乘9号线直达徐家汇。",
     "highlights": ["C33", "C34", "D01", "D02"],
     "optional_stops": ["D03", "D04"],
     "stops": [
         ["C33", "世纪大道乘9号线到肇嘉浜路，换7号线一站到常熟路，走到淮海中路与宝庆路口，沿宝庆路往南。"],
         ["C34", "宝庆路经桃江路接衡山路，继续往西南走到港汇广场旁的徐家汇站。想短走可从1号线衡山路站起步。"],
         ["D01", "过徐家汇路口沿漕溪北路南行到书院，09:00开门。只逛徐家汇可乘9号线直接过来。"],
         ["D02", "天主堂就在书院旁。周四游客09:00开放，15:30停入。临时礼拜以现场为准。"],
         ["D03", "有时间再从天主堂沿南丹路走到光启公园。"],
         ["D04", "有余裕再步行到土山湾博物馆看近代美术教育，16:00停入。"]
     ]}
]


FIELDS = {
    "路线": "route", "名称": "name", "理由": "reason", "类别": "kind",
    "最佳时间": "best", "开放与关闭": "hours", "成人门票": "ticket",
    "预约": "booking", "购票或预约方式": "channel", "百度搜索名": "query",
    "上一站交通": "transit", "提醒": "note"
}


def read_places():
    sources = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    visitor_references = json.loads((ROOT / "visitor-references.json").read_text(encoding="utf-8"))
    with (ROOT / "places.tsv").open(encoding="utf-8", newline="") as source:
        indexed = []
        counts = dict.fromkeys(ROUTES, 0)
        for row in csv.DictReader(source, delimiter="\t"):
            place = {output: row[key] for key, output in FIELDS.items()}
            route = place["route"]
            counts[route] += 1
            place["id"] = f"{route}{counts[route]:02}"
            if place["id"] in VISITED:
                place["visited"] = True
            elif place["id"] in MAP_ONLY:
                place["map_only"] = True
            place["coord"] = [float(row["纬度"]), float(row["经度"])]
            place["source"] = sources[row["来源"]]
            if place["name"] in visitor_references:
                place["reference"] = visitor_references[place["name"]]
            if not 0 < len(place["reason"]) < 10:
                raise ValueError(f'游览理由长度不符：{place["name"]}')
            indexed.append(place)
        return indexed


def script_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def build(output):
    template = (ROOT / "map.template.html").read_text(encoding="utf-8")
    places = read_places()
    places_by_id = {place["id"]: place for place in places}
    daily_ids = set()
    for day in DAYS:
        stop_ids = [stop_id for stop_id, _ in day["stops"]]
        if len(stop_ids) != len(set(stop_ids)):
            raise ValueError(f'当天路线包含重复点：{day["name"]}')
        if not set(day["highlights"]).issubset(stop_ids):
            raise ValueError(f'重点不在当天路线中：{day["name"]}')
        if not set(day.get("closed_stops", [])).issubset(stop_ids):
            raise ValueError(f'闭馆提示不在当天路线中：{day["name"]}')
        if not set(day.get("optional_stops", [])).issubset(stop_ids):
            raise ValueError(f'可选点不在当天路线中：{day["name"]}')
        daily_ids.update(stop_ids)
    if daily_ids & MAP_ONLY or (daily_ids | MAP_ONLY) != places_by_id.keys():
        raise ValueError("每日路线和总图备查点须合计覆盖全部景点")
    dining = json.loads((ROOT / "dining.json").read_text(encoding="utf-8"))
    for restaurant in dining:
        restaurant["route"] = places_by_id[restaurant["after"]]["route"]
        restaurant.setdefault("query", restaurant["name"])
    evenings = json.loads((ROOT / "evenings.json").read_text(encoding="utf-8"))
    if len(evenings) != len(DAYS):
        raise ValueError("每一天须有对应的日期信息")
    points_by_id = {p["id"]: p for p in places + dining}
    for evening in evenings:
        if "points" not in evening:
            continue
        evening["points"] = [
            {key: points_by_id[p][key] for key in ("name", "coord")} if isinstance(p, str) else p
            for p in evening["points"]
        ]
    replacements = {
        "PLACE_COUNT": str(len(places)),
        "DINING_COUNT": str(len(dining)),
        "LEAFLET_CSS": (ROOT / "vendor/leaflet.css").read_text(encoding="utf-8"),
        "LEAFLET_JS": (ROOT / "vendor/leaflet.min.js").read_text(encoding="utf-8"),
        "MAP_DATA": script_json({
            "routes": ROUTES,
            "days": DAYS,
            "evenings": evenings,
            "places": places,
            "dining": dining,
            "basemap": json.loads((ROOT / "basemap.json").read_text(encoding="utf-8"))
        })
    }
    html = re.sub(r"@@([A-Z_]+)@@", lambda match: replacements[match[1]], template)
    output.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=ROOT / "shanghai-map.html")
    build(parser.parse_args().output)
