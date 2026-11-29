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
          "transit": "世纪公园—科技馆—上博东馆可步行。2号线上海科技馆站接陆家嘴，接着步行。东昌路渡口可搭东金线回浦西，晚间用2号线。"}
}
DAYS = [
    {"name": "上博东馆、陆家嘴与外滩夜景",
     "summary": "从住处出发，10:00先逛上博东馆，再去陆家嘴。乘渡轮过江，串起老城厢、人民广场和南京路。下午想进自然博物馆或规划馆，可择一并在16:00前到。想看亮灯，17:50左右到外滩。",
     "highlights": ["E03", "E04", "E06", "E09", "E10", "A03", "A05"],
     "closed_stops": ["E08"],
     "stops": [
         ["E03", "从陆家嘴软件园附近出发，到丁香路一侧地下1层东门。散客带有效证件原件，10:00开馆。"],
         ["E05", "回上海科技馆站乘2号线到陆家嘴站，再步行到中心绿地。"],
         ["E04", "从绿地向南走到上海中心。"],
         ["E06", "从上海中心沿人行连廊走向陆家嘴环形天桥。"],
         ["E07", "由环形天桥步行到东方明珠。登高可和上海中心选其一。"],
         ["E08", "从东方明珠向江边走。美术馆临时闭馆，可继续沿公共滨江步道走。"],
         ["E09", "沿美术馆南侧到滨江步道，对望外滩历史建筑。"],
         ["E10", "沿滨江步道向南到东昌路渡口，搭东金线去金陵东路。"],
         ["A10", "下船沿滨江往南到十六铺。若轮渡停航，可乘14号线到豫园站，再步行到滨江。"],
         ["A09", "从十六铺向南步行到BFC外滩金融中心。"],
         ["A08", "从BFC沿方浜中路向西走到城隍庙。"],
         ["A07", "从城隍庙走到旁边的豫园商城和九曲桥。"],
         ["B01", "从豫园站乘10号线到南京东路，换2号线一站到南京西路再步行。自然博物馆16:00停入。"],
         ["A02", "沿北京西路向东走到人民公园一带的规划馆，16:00停入。"],
         ["A03", "从人民广场向东走南京路步行街。"],
         ["A04", "步行街东端临江一侧是和平饭店。"],
         ["A05", "从和平饭店附近过中山东一路到江边。11月30日日落约16:51，常态景观灯约18:00开启。"]
     ]},
    {"name": "科技馆、豫园与虹口",
     "summary": "从世纪公园、科技馆出发，过江看豫园和上海城市史，再沿苏州河接虹口街区与北外滩。想安静逛园林，也可以把豫园当第一站。下午在历史馆、苏州河各馆和虹口街区之间按兴趣取舍。",
     "highlights": ["A06", "B11", "B10", "B09", "B08", "B07", "B06"],
     "stops": [
         ["E01", "从世纪大道站乘2号线到上海科技馆站，从世纪公园1号门一侧进入。"],
         ["E02", "从世纪公园1号门步行到科技馆。"],
         ["A06", "上海科技馆站乘2号线到陆家嘴，换14号线到豫园站再步行。园林16:00停入。"],
         ["A01", "豫园站乘14号线一站到大世界，再穿过人民广场步行至南京西路325号。16:00停入。"],
         ["B02", "从南京西路经西藏中路向北，过苏州河到四行仓库。"],
         ["B03", "沿北苏州河一带东行到上海邮政博物馆。"],
         ["B04", "继续向苏州河口走，到外白渡桥。"],
         ["B05", "中国证券博物馆的黄浦路馆紧邻外白渡桥北端。"],
         ["B09", "从黄浦路馆沿北苏州河、四川北路向西北步行到今潮8弄。"],
         ["B10", "沿四川北路向北走到多伦路。"],
         ["B11", "从多伦路经山阴路向北走到鲁迅公园。"],
         ["B08", "从鲁迅公园南行至虹口足球场站，乘3号线一站到东宝兴路站，再步行到1933老场坊。"],
         ["B07", "沿长阳路方向往东走，纪念馆16:00停入。若优先参观，可从外白渡桥直接前往提篮桥，再回街区。"],
         ["B06", "从纪念馆往江边走，再沿北外滩步道回国客中心一带。"]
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
    if sorted(daily_ids) != sorted(places_by_id):
        raise ValueError("四天路线须覆盖全部景点，每个景点只出现一次")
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
