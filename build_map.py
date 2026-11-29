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
          "transit": "世纪公园—科技馆—上博东馆可步行。2号线上海科技馆站接陆家嘴，晚间可坐2号线回世纪大道，顺路逛世纪汇。"}
}
VISITED = {"A05", "A11", "A12", "E10"}
MAP_ONLY = VISITED | {"A04", "B01"}
DAYS = [
    {"name": "上博东馆、愚园路与南京路西段",
     "summary": "10:00先逛上博东馆，再去陆家嘴，登高挑一座。午饭后乘2号线到中山公园，沿愚园路逛小店、拍弄口，走到江苏路站后乘2号线回人民广场。再逛人民公园和南京东路西段，走到河南中路就能坐地铁回浦东。",
     "highlights": ["E03", "E04", "E06", "C13", "C14", "A03", "E11"],
     "closed_stops": ["E08"],
     "stops": [
         ["E03", "从陆家嘴软件园附近出发，到丁香路一侧地下1层东门。散客带有效证件原件，10:00开馆。"],
         ["E05", "回上海科技馆站乘2号线到陆家嘴站，再步行到中心绿地。"],
         ["E04", "从绿地向南走到上海中心。"],
         ["E06", "从上海中心沿人行连廊走向陆家嘴环形天桥。"],
         ["E07", "由环形天桥步行到东方明珠。登高可和上海中心选其一。"],
         ["E08", "从东方明珠向江边走。美术馆临时闭馆，可继续沿公共滨江步道走。"],
         ["E09", "沿美术馆南侧到滨江步道。若坐轮渡时已走过这段，可从东方明珠直接回陆家嘴站。"],
         ["C13", "午饭后从陆家嘴站乘2号线到中山公园站，8号口出，沿愚园路向东走。下午先走室外街景和小店。"],
         ["C14", "沿愚园路向东到1088弄48号，逛愚园公共市集和愚见，拍拍弄口、沿街招牌和橱窗。"],
         ["C15", "继续往江苏路方向走，到1032弄看岐山村门头、花园住宅外立面。住宅部分从街边看。"],
         ["A13", "步行到江苏路站，乘2号线三站到人民广场，从南京西路一侧进人民公园，顺路拍树影和池边倒影。"],
         ["A02", "公园旁边就是规划馆。想看城市沙盘再进馆，需预约且16:00停入。"],
         ["A03", "从人民广场北侧的西藏中路口向东，经世纪广场到河南中路。沿路看老百货建筑、街面和橱窗。"],
         ["E11", "走到河南中路即到南京东路站，乘2号线到世纪大道站，跟世纪汇指示到LG2的1192弄。"]
     ]},
    {"name": "浦东街巷、豫园与苏州河街区",
     "summary": "浦东从世纪公园、科技馆和碧云红枫路选想看的，接14号线过江到豫园。下午沿苏州河串起莫干山路、虹口的多伦路和四川北路，晚些可以用10号线接大学路、五角场。想多逛街，就从园林、场馆里挑一两处。",
     "highlights": ["A06", "A07", "B14", "B08", "B10", "B09", "B12"],
     "stops": [
         ["E01", "从世纪大道站乘2号线到上海科技馆站，从世纪公园1号门一侧进入。"],
         ["E02", "从世纪公园1号门步行到科技馆。"],
         ["E12", "上海科技馆站乘2号线到世纪大道，换9号线到蓝天路，再乘14号线一站到黄杨路。沿红枫路看社区街巷和花园建筑。"],
         ["A06", "从黄杨路站乘14号线直达豫园。若从科技馆直接过江，可坐2号线到陆家嘴换14号线。园林16:00停入。"],
         ["A07", "出园后走到旁边的豫园商城和九曲桥。"],
         ["A08", "沿豫园商城步行到相邻的城隍庙。"],
         ["A09", "从城隍庙沿方浜中路向东走到十六铺南段的滨水街区。"],
         ["A10", "从十六铺南段沿江向北走。若已走过这段，可以从老城厢直接去豫园站。"],
         ["A01", "回豫园站乘14号线一站到大世界，再穿过人民广场步行至南京西路325号。16:00停入。"],
         ["B14", "人民广场站乘2号线一站到南京西路，换13号线到江宁路，步行接苏州河南岸的莫干山路街区。"],
         ["B02", "沿苏州河往东走，或在江宁路站乘13号线一站到汉中路再步行过来。直接从人民广场出发可沿西藏中路过河。"],
         ["B03", "沿北苏州河一带东行到上海邮政博物馆。"],
         ["B04", "继续走到苏州河口。若已走过外白渡桥，可直接在北岸接证券博物馆。"],
         ["B05", "中国证券博物馆的黄浦路馆紧邻外白渡桥北端。"],
         ["B06", "从外白渡桥沿江向东到国客中心。"],
         ["B07", "国际客运中心站乘12号线一站到提篮桥，再往长阳路走。16:00停入，想进馆可少走一段滨江。"],
         ["B08", "从纪念馆往西经海伦路、溧阳路到1933老场坊。也可乘12号线到国际客运中心站再步行。白天可拍混凝土廊桥和旋梯。"],
         ["B11", "步行到东宝兴路站，乘3号线一站到虹口足球场，再走到鲁迅公园。"],
         ["B10", "从鲁迅公园经山阴路南行至多伦路。"],
         ["B09", "沿四川北路向南到今潮8弄，沿路看商街和石库门弄堂。"],
         ["B12", "从四川北路站乘10号线到江湾体育场站，步行到创智天地广场和大学路。"],
         ["B13", "沿淞沪路向南走到五角场环岛，逛广场周围的街巷和商业空间，走完从五角场站返程。"]
     ]},
    {"name": "从新天地到梧桐街区",
     "summary": "从新天地和思南公馆到田子坊、淮海中路，再去长宁的上生·新所和新华路。接着沿武康路、安福路回静安，走南京西路、吴江路和张园。想进静安寺请在17:00前到，想在17:30吃帅帅就缩短中间走街的一段。",
     "highlights": ["C02", "C05", "C17", "C08", "C10", "C12"],
     "stops": [
         ["C02", "从世纪大道站乘9号线到马当路，换13号线一站到一大会址·新天地。纪念馆16:30停入。"],
         ["C01", "纪念馆隔壁是新天地石库门街巷。"],
         ["C03", "沿复兴中路向西步行到复兴公园。"],
         ["C04", "从公园南侧走到思南公馆。"],
         ["C05", "沿思南路向南到泰康路田子坊。"],
         ["C06", "从泰康路经瑞金二路一带向西北步行接淮海中路。"],
         ["C07", "经淮海中路、复兴中路一带到黑石公寓。"],
         ["C18", "从上海图书馆站乘10号线到虹桥路，换3或4号线一站到延安西路，再步行到上生·新所。沿园区公共街巷看老俱乐部和泳池。"],
         ["C17", "从上生·新所沿番禺路往南到新华路，顺着梧桐街景往东走，拍211弄与329弄的洋房门头。"],
         ["C08", "沿新华路向东，经淮海西路到武康大楼。可站在对面人行道拍船首形转角。"],
         ["C09", "从武康大楼所在路口沿武康路向北走。"],
         ["C10", "在武康路北段接安福路。"],
         ["C11", "沿常熟路一带向北步行到静安寺。"],
         ["C16", "从静安寺搭2号线一站到南京西路，连走吴江路、丰盛里和茂名北路。"],
         ["C12", "从丰盛里沿茂名北路步行到张园，拍红砖门头和弄堂，再去长乐路吃饭。"]
     ]},
    {"name": "七宝老街、徐家汇与前滩",
     "summary": "上午从浦东乘9号线去七宝走水乡老街，再坐9号线到徐家汇。下午经龙华走西岸，从梦中心乘11号线过江，接前滩公园巷。想轻松些可从徐家汇开始，馆和寺都按兴趣选。",
     "highlights": ["D11", "D01", "D06", "D07", "D08", "E13"],
     "stops": [
         ["D11", "从世纪大道站乘9号线直达七宝站，再步行到南北大街。沿蒲汇塘看桥和水乡街巷。"],
         ["D01", "从七宝站乘9号线回徐家汇。也可从世纪大道站直接到徐家汇，少一段走路。"],
         ["D02", "天主堂就在书院旁，15:30停入。"],
         ["D03", "从天主堂沿南丹路走到光启公园。"],
         ["D04", "从光启公园步行到蒲汇塘路的土山湾博物馆，16:00停入。"],
         ["D05", "回徐家汇站乘11号线到龙华站，再步行到龙华烈士陵园。馆内16:00停入，陵园17:00停入。"],
         ["D06", "沿龙华西路、龙华路一带走到相邻的龙华寺，通常16:30关门。"],
         ["D09", "从龙华站搭12号线一站到龙华中路，再步行去滨江滑板公园。"],
         ["D10", "从滑板公园走到相邻的龙美术馆西岸馆，周四冬令时16:30停入。"],
         ["D08", "沿徐汇滨江往南到西岸美术馆，17:00停入。"],
         ["D07", "继续沿江向南到西岸梦中心，看筒仓和旧船坞，可以就近吃饭。"],
         ["E13", "从梦中心走到云锦路站，乘11号线到东方体育中心，步行到前滩公园巷。逛完可用6号线回浦电路。"]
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
    daily_ids = []
    for day in DAYS:
        stop_ids = [stop_id for stop_id, _ in day["stops"]]
        if not set(day["highlights"]).issubset(stop_ids):
            raise ValueError(f'重点不在当天路线中：{day["name"]}')
        if not set(day.get("closed_stops", [])).issubset(stop_ids):
            raise ValueError(f'闭馆提示不在当天路线中：{day["name"]}')
        daily_ids.extend(stop_ids)
    if sorted(daily_ids + list(MAP_ONLY)) != sorted(places_by_id):
        raise ValueError("每日路线和总图备查点须覆盖全部景点，各出现一次")
    dining = json.loads((ROOT / "dining.json").read_text(encoding="utf-8"))
    for restaurant in dining:
        restaurant["route"] = places_by_id[restaurant["after"]]["route"]
        restaurant.setdefault("query", restaurant["name"])
    evenings = json.loads((ROOT / "evenings.json").read_text(encoding="utf-8"))
    if len(evenings) != len(DAYS):
        raise ValueError("每一天须有对应的夜游安排")
    points_by_id = {p["id"]: p for p in places + dining}
    for evening in evenings:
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
