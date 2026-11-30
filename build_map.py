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
    "A04", "B01", "B09", "B12", "B13", "B14", "C01", "C02", "C05", "C12", "C16",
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
    {"name": "豫园老城厢、苏州河口与虹口",
     "summary": "上午逛豫园、九曲桥和城隍庙。午饭后，上海市历史博物馆和四行仓库二选一。之后用白天光线走苏州河岸、拍邮政大楼和乍浦路桥，再去1933看老厂房，沿山阴路和多伦路走到晚饭。沿路其他点标为可选。",
     "highlights": ["A06", "A07", "A08", "B02", "B15", "B16", "B08", "B17", "B10"],
     "optional_stops": ["A09", "A10", "C03", "C04", "A01", "B03", "B04", "B05", "B06", "B07", "B11"],
     "stops": [
         ["A06", "从世纪大道站乘2号线到陆家嘴，换14号线一站到豫园。园林09:00开放，16:00停入。"],
         ["A07", "出园后走到旁边的豫园商城和九曲桥。"],
         ["A08", "沿豫园商城步行到相邻的城隍庙。"],
         ["A09", "从城隍庙沿方浜中路向东走到十六铺南段的滨水街区。"],
         ["A10", "从十六铺南段沿江向北走。若已走过这段，可以从老城厢直接去豫园站。"],
         ["C03", "上午逛完还有空，可从豫园站乘10号线两站到一大会址·新天地，再步行到复兴公园。也可留到周三。"],
         ["C04", "从复兴公园南侧走到思南公馆旁的思南路，沿公共街道看老洋房。也可留到周三。"],
         ["A01", "从豫园站乘14号线一站到大世界，再步行到南京西路325号。喜欢上海城市史选这家，16:00前到。"],
         ["B02", "从豫园站乘10号线到天潼路，换12号线一站到曲阜路。看抗战故事选这家。若已经进过历史馆，可以经过仓库的弹孔墙再去河边。"],
         ["B15", "从四行仓库沿北苏州路往东散步，经过浙江路桥和福建路桥。如果参观的是历史馆，从西藏中路往北跨过苏州河也能接上。"],
         ["B03", "沿河到四川路桥，在户外就能看邮政大楼，走过顺手拍。馆内16:00停入。"],
         ["B16", "从邮政大楼沿北苏州路走到乍浦路桥，站在桥上朝西拍钟楼和苏州河。"],
         ["B04", "继续向东几分钟到苏州河口。若外滩行已走过这段，乍浦路桥拍完即可往虹口走。"],
         ["B05", "中国证券博物馆的黄浦路馆紧邻外白渡桥北端。"],
         ["B06", "从外白渡桥沿江向东到国客中心。"],
         ["B07", "国际客运中心站乘12号线一站到提篮桥，再往长阳路走。16:00停入，想进馆可少走一段滨江。"],
         ["B08", "从乍浦路桥或外白渡桥往北，经吴淞路和溧阳路步行到1933。若从提篮桥过来，沿海伦路往西。白天拍一组廊桥、旋梯和中庭光影就够。"],
         ["B17", "从1933沿溧阳路一带向北去山阴路，沿街看住宅阳台、红砖门头，也可以连着走甜爱路。"],
         ["B11", "沿山阴路或甜爱路去鲁迅公园东侧。想休息时进公园走一圈，随后回到多伦路。"],
         ["B10", "从山阴路南段接多伦路，沿街看老房子。想在虹口吃饭可留在山阴路、四川北路一带。"]
     ]},
    {"name": "愚园路、武康路与长乐路",
     "summary": "从愚园路、岐山村一路走到武康路。喜欢安静街景可到湖南路和复兴西路，若安福路人挤就顺势换街。终点是长乐路一带，沿路标出了上生·新所、静安寺、复兴公园和思南路等可取舍的点，饭点前留好返回长乐路的时间。",
     "highlights": ["C13", "C15", "C08", "C09", "C19"],
     "optional_stops": ["C18", "C17", "C20", "C10", "C11", "C06", "C07", "C03", "C04"],
     "stops": [
         ["C13", "从世纪大道站乘2号线到中山公园站，8号口出，沿愚园路向东走。"],
         ["C14", "沿愚园路向东到1088弄48号，看公共市集、弄口和沿街橱窗。"],
         ["C15", "继续往江苏路方向走，到1032弄看岐山村门头和街边洋房外观。"],
         ["C18", "从岐山村经安西路、延安西路一带向南到上生·新所，逛园区街巷。"],
         ["C17", "从上生·新所沿番禺路往南到新华路，顺着梧桐街景往东走，拍211弄与329弄的洋房门头。"],
         ["C08", "沿新华路向东，经淮海西路到武康大楼。若从愚园路直接来，江苏路站坐11号线一站到交通大学，出站步行。"],
         ["C09", "从武康大楼所在路口沿武康路向北走。"],
         ["C20", "从武康路拐进湖南路或复兴西路，拍窗和围墙细节。走短一点可在永福路附近折回。"],
         ["C10", "在武康路北段接安福路。"],
         ["C11", "想看古寺，可从安福路沿常熟路向北接静安寺。平时17:00关门。"],
         ["C07", "若往复兴中路继续走，黑石公寓靠近上海图书馆站。看建筑入口和街景即可。"],
         ["C06", "从黑石公寓往东，沿复兴中路或淮海中路接陕西南路一带。"],
         ["C03", "在淮海中路这头有空，可继续向东接复兴公园南门。周二已经去过的话可略过。"],
         ["C04", "从复兴公园南侧接思南路看街上的洋房外观。周二已经去过的话可略过。"],
         ["C19", "从静安寺站乘2号线一站到南京西路，沿茂名路往南。若逛完思南一带，可由复兴中路和瑞金二路向西北步行到进贤路。"]
     ]},
    {"name": "徐家汇半日",
     "summary": "按上午半天来排，只走徐家汇一个片区。9号线直达，先看书院和贴邻的天主堂，再沿南丹路到光启公园。还有时间再进土山湾博物馆，走完直接返程。",
     "highlights": ["D01", "D02", "D03"],
     "optional_stops": ["D04"],
     "stops": [
         ["D01", "从世纪大道站坐9号线直达徐家汇。书院09:00开门，可从二楼露台看对面的教堂。"],
         ["D02", "天主堂在书院旁，周四游客09:00开放，15:30停入。临时礼拜以现场为准。"],
         ["D03", "从天主堂沿南丹路走到光启公园。"],
         ["D04", "时间够可从光启公园步行到蒲汇塘路的土山湾博物馆，看老牌楼和孤儿院工艺教育史。16:00停入。"]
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
