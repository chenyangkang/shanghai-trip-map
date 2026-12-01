# 上海四日地图

用 Python 生成的上海旅行地图，包含 96 个景点和街区点位、五条地区路线和四天游览安排。点位可在不同天作为「顺路可选」重复出现。已去过的地点有灰色勾号，其他点可在总图或地区视图备查。点位附游览理由、建议时段、开放及关闭时间、成人参考票价、预约要求及渠道。

「显示顺路餐馆」会在景点之间显示可选用餐处。每家附招牌菜、价格参考、高德门店与上榜或本地推荐来源。高德截图排名是当时显示的名次。

11 月 30 日至 12 月 2 日可以展开「晚上」查看走法与回浦东的路线。12 月 1 日傍晚走北外滩，12 月 2 日串联武康路、安福路和衡复小街，12 月 3 日由宝庆路、衡山路走到徐家汇，保留半天。

## 在本机使用

在项目目录运行以下命令，随后用浏览器打开 `shanghai-map.html`。生成过程只用 Python 3.9 及以上版本的标准库。

```bash
python build_map.py
```

地图底图、标注和票务文字支持离线浏览。打开预约网页或在百度地图查询公交、地铁需要联网。定位需要浏览器许可。若浏览器限制本地文件的定位权限，可在项目目录运行 `python -m http.server 3000`，使用 `http://localhost:3000/shanghai-map.html`，也可直接在景点卡片里输入起点。

## GitHub Actions

推送代码或提交 PR 后，**Build Shanghai trip map** 会生成并上传 `shanghai-trip-map` 产物。在 GitHub 仓库的 **Actions** → 对应构建 → **Artifacts** 下载并解压后，即可打开 `index.html`。

如需上线，先在仓库 **Settings → Pages → Source** 选择 **GitHub Actions**，随后在默认分支手动运行 **Build Shanghai trip map** 并勾选发布。仓库的 GitHub Pages 使用资格和访问范围取决于 GitHub 方案和仓库设置。

## 数据来源

- 底图道路、水系和公园来自 [OpenStreetMap](https://www.openstreetmap.org/copyright)，按 ODbL 提供。点位使用 WGS84，街区采用代表位置。
- [places.tsv](places.tsv) 保存点位和游览信息，[sources.json](sources.json) 保存参考链接。现场和馆方公告优先。
- [visitor-references.json](visitor-references.json) 收录可阅读的游客实评、实拍游记和现场走访链接，并注明旅行者提供的小红书截图里的步行建议。开放及票务信息另见各地点的资料页。
- [dining.json](dining.json) 保存餐馆及其对应的路线点，门店和榜单链接可在点位内查看。
- [evenings.json](evenings.json) 保存按出行日期安排的夜游和来源。
- 互动地图使用 [Leaflet](https://leafletjs.com/)。百度交通使用 [百度地图调起 API](https://lbsyun.baidu.com/docs/webapi?title=mapadjustment%2Furi%2Fweb)。定位由浏览器处理，选择「从我的位置查公交」时会把起点坐标传给百度地图。
