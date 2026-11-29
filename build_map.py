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
    {"name": "陆家嘴、豫园与外滩夜景",
     "summary": "从浦东出发，上午逛陆家嘴，中午过江去豫园，下午走南京路。日落前约30分钟到外滩观景平台，留到对岸亮灯。看完可从南京东路站搭2号线回浦东。",
     "stops": [
         ["E06", "从世纪大道站可乘2号线到陆家嘴站，出站上环形天桥。"],
         ["E04", "由天桥步行到上海中心，也可以改登东方明珠。"],
         ["E09", "步行去浦东滨江，从江对岸看外滩建筑。"],
         ["E10", "沿滨江步道向南到东昌路渡口，搭东金线去金陵东路。"],
         ["A06", "下船往西步行去豫园，16:00停止入园；常规周一闭园。若轮渡停航，可从陆家嘴站乘14号线到豫园站。"],
         ["A03", "从豫园步行向北，逛南京东路步行街东段。"],
         ["A05", "从南京东路步行街往东走到江边。看完亮灯，可步行到南京东路站搭2号线回浦东。"]
     ]},
    {"name": "虹口的街巷与江岸",
     "summary": "公园晨练 → 文学街巷 → 石库门商圈 → 旧工业建筑 → 一座纪念馆 → 北外滩。偏爱抗战史可把纪念馆换成四行仓库。",
     "stops": [
         ["B11", "从世纪大道站可乘4号线至海伦路，再沿四川北路步行到鲁迅公园。"], ["B10", "从鲁迅公园南门步行到多伦路。"],
         ["B09", "沿四川北路往南。"], ["B08", "步行去溧阳路。"],
         ["B07", "步行去长阳路，也可用12号线国际客运中心到提篮桥。"],
         ["B06", "从纪念馆向江边走，再沿滨江到国客中心段。"]
     ]},
    {"name": "从里弄走到梧桐街区",
     "summary": "一处历史展 → 公园晨间活动 → 里弄小店 → 街角公寓 → 戏剧与咖啡 → 更新后的石库门商圈。",
     "stops": [
         ["C02", "从世纪大道站可乘9号线到马当路，换13号线一站到一大会址·新天地。"], ["C03", "沿复兴中路向西。"],
         ["C05", "从公园向南步行到泰康路。"],
         ["C08", "打浦桥站乘9号线到陕西南路，换10号线至交通大学。"],
         ["C10", "沿武康路附近的梧桐街巷走到安福路。"],
         ["C12", "可以走到静安寺站，搭2号线一站至南京西路。"]
     ]},
    {"name": "徐家汇到西岸",
     "summary": "当代书院 → 公园里的徐光启墓 → 龙华古寺 → 工厂改造商圈 → 一座美术馆 → 江边滑板。看展可在西岸美术馆与龙美术馆中选一座。",
     "stops": [
         ["D01", "从世纪大道站可乘9号线直达徐家汇。"], ["D03", "从书院走到南丹路。"],
         ["D06", "回徐家汇站搭11号线到龙华站。"],
         ["D07", "搭11号线到云锦路站，再走到江边。"],
         ["D08", "沿滨水步道往北。"],
         ["D09", "沿江继续向北，在滑板公园结束。"]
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
    for day in DAYS:
        if any(stop_id not in places_by_id for stop_id, _ in day["stops"]):
            raise ValueError(f'精选路线含未知点位：{day["name"]}')
    dining = json.loads((ROOT / "dining.json").read_text(encoding="utf-8"))
    for restaurant in dining:
        restaurant["route"] = places_by_id[restaurant["after"]]["route"]
        restaurant["query"] = restaurant["name"]
    replacements = {
        "PLACE_COUNT": str(len(places)),
        "DINING_COUNT": str(len(dining)),
        "LEAFLET_CSS": (ROOT / "vendor/leaflet.css").read_text(encoding="utf-8"),
        "LEAFLET_JS": (ROOT / "vendor/leaflet.min.js").read_text(encoding="utf-8"),
        "MAP_DATA": script_json({
            "routes": ROUTES,
            "days": DAYS,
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
