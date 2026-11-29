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
    "B": {"name": "苏州河与虹口", "color": "#624499",
          "summary": "码头、战时记忆与近代文学",
          "transit": "从13号线自然博物馆站出发，沿苏州河向东。虹口段可用10/12号线，鲁迅公园附近是3/8号线虹口足球场站。"},
    "C": {"name": "里弄与梧桐街区", "color": "#9e540d",
          "summary": "石库门、洋房、音乐与街边商店",
          "transit": "从10/13号线一大会址·新天地站出发。各街区主要靠走，累了用9号线打浦桥、1/10/12号线陕西南路、10/11号线交通大学等站缩短路线。"},
    "D": {"name": "徐家汇、龙华与西岸", "color": "#157449",
          "summary": "从教堂与古寺走到工业滨江",
          "transit": "徐家汇用11号线接龙华、云锦路。到西岸后沿滨江步道向北，龙美术馆附近可从7/12号线龙华中路站离开。"},
    "E": {"name": "浦东新城与陆家嘴", "color": "#086882",
          "summary": "公园、博物馆与摩天楼",
          "transit": "世纪公园—科技馆—上博东馆可步行。2号线上海科技馆站接陆家嘴，晚间可坐2号线回世纪大道，顺路逛世纪汇。"}
}
VISITED = {"A05", "A11", "A12", "E10"}
MAP_ONLY = VISITED | {"A04"}
DAYS = [
    {"name": "上博东馆、陆家嘴与人民广场",
     "summary": "从浦东出发，10:00先逛上博东馆，再去陆家嘴，登高挑一座即可。过江坐2号线，下午在自然博物馆和规划馆里择一，16:00前到。南京东路只走人民广场到河南中路的西段，再从南京东路站坐2号线回世纪大道。",
     "highlights": ["E03", "E04", "E06", "B01", "A03", "E11"],
     "closed_stops": ["E08"],
     "stops": [
         ["E03", "从陆家嘴软件园附近出发，到丁香路一侧地下1层东门。散客带有效证件原件，10:00开馆。"],
         ["E05", "回上海科技馆站乘2号线到陆家嘴站，再步行到中心绿地。"],
         ["E04", "从绿地向南走到上海中心。"],
         ["E06", "从上海中心沿人行连廊走向陆家嘴环形天桥。"],
         ["E07", "由环形天桥步行到东方明珠。登高可和上海中心选其一。"],
         ["E08", "从东方明珠向江边走。美术馆临时闭馆，可继续沿公共滨江步道走。"],
         ["E09", "沿美术馆南侧到滨江步道。若坐轮渡时已走过这段，可从东方明珠直接回陆家嘴站。"],
         ["B01", "回陆家嘴站，乘2号线过江到南京西路站，再步行去自然博物馆。16:00停入。"],
         ["A02", "沿北京西路向东走到人民公园一带的规划馆，16:00停入。"],
         ["A03", "从人民广场北侧的西藏中路口向东，沿南京东路走到河南中路。途中可逛世纪广场、永安百货，或在沈大成买糕团。"],
         ["E11", "走到河南中路即到南京东路站，乘2号线到世纪大道站，跟世纪汇指示到LG2的1192弄。"]
     ]},
    {"name": "科技馆、豫园与虹口",
     "summary": "从世纪公园和科技馆出发，把豫园园林、九曲桥、城隍庙放在一起走。BFC和十六铺可视已走过的范围取舍。下午挑一两家馆，再接鲁迅公园、多伦路和今潮8弄。想早一点看园林，可从豫园开逛。",
     "highlights": ["A06", "A07", "A08", "B07", "B08", "B10", "B09"],
     "stops": [
         ["E01", "从世纪大道站乘2号线到上海科技馆站，从世纪公园1号门一侧进入。"],
         ["E02", "从世纪公园1号门步行到科技馆。"],
         ["A06", "上海科技馆站乘2号线到陆家嘴，换14号线到豫园站再步行。园林16:00停入。"],
         ["A07", "出园后走到旁边的豫园商城和九曲桥。"],
         ["A08", "沿豫园商城步行到相邻的城隍庙。"],
         ["A09", "从城隍庙沿方浜中路向东走到BFC，想逛商场再往这边走。"],
         ["A10", "从BFC沿江往北到十六铺。若已走过这段，直接从老城厢去豫园站。"],
         ["A01", "回豫园站乘14号线一站到大世界，再穿过人民广场步行至南京西路325号。16:00停入。"],
         ["B02", "从南京西路经西藏中路向北，过苏州河到四行仓库。"],
         ["B03", "沿北苏州河一带东行到上海邮政博物馆。"],
         ["B04", "继续走到苏州河口。若已走过外白渡桥，可直接在北岸接证券博物馆。"],
         ["B05", "中国证券博物馆的黄浦路馆紧邻外白渡桥北端。"],
         ["B06", "从外白渡桥沿江向东到国客中心，北外滩滨江可当白天支线。"],
         ["B07", "国际客运中心站乘12号线一站到提篮桥，再往长阳路走。16:00停入，想进馆可跳过滨江支线。"],
         ["B08", "从纪念馆往西经海伦路、溧阳路到1933老场坊。也可由提篮桥站乘12号线到国际客运中心站再步行。"],
         ["B11", "步行到东宝兴路站，乘3号线一站到虹口足球场，再走到鲁迅公园。"],
         ["B10", "从鲁迅公园经山阴路南行至多伦路。"],
         ["B09", "沿四川北路向南到今潮8弄，傍晚可在这里吃饭、逛弄堂。"]
     ]},
    {"name": "从新天地到梧桐街区",
     "summary": "一大会址和新天地相邻，接着到复兴公园、思南公馆和田子坊。再走淮海路、黑石公寓、武康路和安福路，最后接静安寺与张园。静安寺通常17:00关闭，想进殿就把梧桐街区段走短些。",
     "highlights": ["C02", "C03", "C05", "C08", "C10", "C12"],
     "stops": [
         ["C02", "从世纪大道站乘9号线到马当路，换13号线一站到一大会址·新天地。纪念馆16:30停入。"],
         ["C01", "纪念馆隔壁是新天地石库门街巷。"],
         ["C03", "沿复兴中路向西步行到复兴公园。"],
         ["C04", "从公园南侧走到思南公馆。"],
         ["C05", "沿思南路向南到泰康路田子坊。"],
         ["C06", "从泰康路经瑞金二路一带向西北步行接淮海中路。"],
         ["C07", "经淮海中路、复兴中路一带到黑石公寓。"],
         ["C08", "沿淮海中路西行，或从陕西南路站搭10号线到交通大学站再步行。"],
         ["C09", "从武康大楼所在路口沿武康路向北走。"],
         ["C10", "在武康路北段接安福路。"],
         ["C11", "沿常熟路一带向北步行到静安寺。"],
         ["C12", "从静安寺搭2号线一站到南京西路，再步行到张园。"]
     ]},
    {"name": "徐家汇、龙华与西岸",
     "summary": "徐家汇书院和天主堂相邻，接光启公园、土山湾。搭11号线去龙华，随后从滨江北段向南走，两座美术馆可择一，最后在西岸梦中心吃饭、看工业滨江夜景。",
     "highlights": ["D01", "D03", "D06", "D07", "D08", "D09"],
     "stops": [
         ["D01", "从世纪大道站乘9号线直达徐家汇。"],
         ["D02", "天主堂就在书院旁，15:30停入。"],
         ["D03", "从天主堂沿南丹路走到光启公园。"],
         ["D04", "从光启公园步行到蒲汇塘路的土山湾博物馆，16:00停入。"],
         ["D05", "回徐家汇站乘11号线到龙华站，再步行到龙华烈士陵园。馆内16:00停入，陵园17:00停入。"],
         ["D06", "沿龙华西路、龙华路一带走到相邻的龙华寺，通常16:30关门。"],
         ["D09", "从龙华站搭12号线一站到龙华中路，再步行去滨江滑板公园。"],
         ["D10", "从滑板公园走到相邻的龙美术馆西岸馆，周四冬令时16:30停入。"],
         ["D08", "沿徐汇滨江往南到西岸美术馆，17:00停入。"],
         ["D07", "继续沿江向南到西岸梦中心。若想看园区夜景可以就近吃饭。"]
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
        raise ValueError("每日路线和仅在总图显示的点须覆盖全部景点，各出现一次")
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
