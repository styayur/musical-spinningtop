# Spinning Top · 每日音乐剧

每天打开一张音乐剧卡片，读简介，查出处。同一天在同一浏览器中刷新，抽到的仍是那一部。

**实验版。** 随程序提供的片库快照采于 2026 年 9 月 25 日（UTC+8），共 2,650 个条目，含部分相近剧种。各条目的资料和配图详略不一。片库未收录所有剧目，也不提供实时演出或票务信息。

[English](README.md) · [打开每日卡片](https://styayur.github.io/musical-spinningtop/) · [资料来源](docs/data-provenance.md) · [发行版本](https://github.com/styayur/musical-spinningtop/releases) · [反馈问题](https://github.com/styayur/musical-spinningtop/issues)

[![build](https://github.com/styayur/musical-spinningtop/actions/workflows/ci.yml/badge.svg)](https://github.com/styayur/musical-spinningtop/actions/workflows/ci.yml)

![Daily musical card](docs/assets/daily-card.png)

## 打开每日卡片

用日期选择器查看其他日期，首次打开时才会抽取。翻面查看百科与来源链接。每日抽取和自由抽取各自按轮次去重，两种模式可能抽到同一剧目。

网站发布在 [GitHub Pages](https://styayur.github.io/musical-spinningtop/)，无需 Python。浏览器使用 `crypto.getRandomValues` 和拒绝采样避免取模偏差，使用 IndexedDB 事务保存每日结果与抽取周期。每日日期以浏览器所在时区为准；同一浏览器的多个标签页共享记录，不同浏览器/设备分别保存，清除网站数据会重置历史。

网站首次下载片库后保存数据缓存，后续可在数据接口暂时不可用时继续抽取。它没有离线应用壳：完全断网时重新打开网页仍取决于浏览器对页面本身的缓存。网站的“检查片库更新”下载最新发布快照；Python 本地版则直接从 Wikipedia 抓取。网页摘要使用发布时附带的数据，实时获取中文简介请使用本地版。算法插画随网站文件提供；未核实的远端原图不是主画面。生成器离线，不等于从未打开过的网站可以断网首次使用。

GitHub Actions 在每次推送 `main` 后执行后端与浏览器测试，再部署网站；每周一 UTC 04:23 尝试重抓片库与摘要并部署。定时抓取失败会保留上一版网站。定时快照通过网站的 `data/site-catalog.json` 提供，不自动提交到仓库，Release 中的数据保持发布时版本。

## 分享作品

卡片操作区下方的单一分享图标提供设备原生分享（浏览器支持时）、X、Facebook、WhatsApp、Threads、复制链接及保存卡片。所有分享均需主动点击，不自动发布。平台预览可能不同；无法直接附加图片时，可保存 1200 × 630 PNG 后手动附加。

分享卡片缓存第 2 版使用 resvg-py 离线渲染 PNG，使用 fontTools 读取随附的 Noto Serif CJK 字体度量，复核时由 PyPNG 检查输出。部署后的静态网站无需安装这些包或字体。

每部公开作品都有基于稳定 ID 的 `works/<编码ID>.html` 链接。接收者进入只读作品模式，不消耗轮次、不修改每日结果，只有主动选择“回到今日”或“再抽一部”才恢复探索。未知或移除的作品显示不可用页面，不静默替换。本地独有作品不提供虚假的公开链接；Flask 分享公开 HTTPS 地址，不分享 localhost。Open Graph 和 X Card 元数据直接写入 HTML，爬虫无需执行 JavaScript。

首页邀请语和分享组件读取浏览器首选语言：`zh` 及其变体使用中文，其余或缺失时使用英文。不翻译作品原文，也不扩大为全站国际化。

本地版的分享链接需要在线核对。仅在本地收录的作品也可离线保存卡片。参阅[分享示例](docs/ui-sharing-review/verification.md)。

## 启动 Flask

需要 **Python 3.9+**（本次在 Windows / Python 3.14 验证）。

```powershell
git clone https://github.com/styayur/musical-spinningtop.git
cd musical-spinningtop
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

macOS / Linux 使用 `.venv/bin/python`。程序默认仅监听本机 `127.0.0.1:5000`。

```powershell
.venv\Scripts\python.exe app.py 8000 --no-browser
```

环境变量：`PORT` 指定端口，`NO_BROWSER=1` 关闭自动打开浏览器，`SPINNINGTOP_DATA_DIR` 指定运行数据目录（默认 `data/runtime`）。该目录还保存按需生成的插画缓存。删除它会重置抽取记录，不会删除程序。

## 随机与存储规则

这里的“随机”是操作系统安全随机源提供的随机抽样，不是按日期取模、热门推荐或固定种子排序。每次从当前模式尚未抽过的剧目集合中均匀抽取。每日结果按运行程序的电脑本地日期分组，同一运行数据目录的使用者共享结果，不同安装各自随机。页面停留在今日时，每分钟检查是否跨日；历史浏览不会自动跳走。

SQLite 的 `BEGIN IMMEDIATE` 事务确保多个标签页或并发请求不会为同一天生成不同结果。更新片库后新增剧目可进入未抽集合，已保存日期不受影响。不要删除 `data/runtime/spinningtop.sqlite3`，否则每日记录、已抽记录和动态资料缓存会重置。

自由抽取使用 POST：同一次请求成功返回一部。不为网络中断的 POST 自动重试，以免重复消耗抽取记录。

## 数据范围与来源

附带快照于 **2026-09-25** 抓取。候选来源为英文 Wikipedia 的 [Musicals by year](https://en.wikipedia.org/wiki/Category:Musicals_by_year)，仅遍历形如 `Category:2026 musicals` 的直接年份分类，完整处理 API 分页；不递归进入音乐电影分类。原始候选 2,676 条，另排除 26 条已识别的小说、电影、电视节目、唱片或团体主条目，实际片库为 2,650 条。排除理由记录在 `data/exclusions.json`，每次更新同样应用。

这不是全球所有音乐剧的完整名录，也不是某地区当前正在演出的剧目列表。来源分类包含部分轻歌剧、歌舞综艺、概念音乐剧等相邻形式；分类、年份和资料完整性取决于来源的社区维护。年份取所属年份分类的最早值，不应理解为统一的百老汇首演年份。

Flask 本地版优先读取中文维基百科，找不到时回退到随附的中文摘要或英文摘录。静态网站只使用随附的资料。可展开英文原文、点击来源核对。部分条目没有简介。主画面使用原创插画；条目题图只有在明确标记可复用时才作为主画面，并不保证是剧照。

官网仅使用原有人工补充的链接，可能随时间失效；其余剧目提供“查找官网与演出”。Fever 按钮是 Google 对 `feverup.com` 的站内搜索，**不代表已找到当前演出或余票**。

抓取遵循 [MediaWiki Categorymembers](https://www.mediawiki.org/wiki/API:Categorymembers) 与 [Continue](https://www.mediawiki.org/wiki/API:Continue) 协议：同一进程可用三个工作线程准备数据，但实际请求串行发送，收到响应后至少间隔 0.5 秒。遇到暂时性错误时，每个请求最多尝试三次。详情见[维基媒体请求规则](docs/wikimedia-refresh.md)。摘要以 20 个页面为一批抓取。详情请求合并去重，最多排队 12 部；成功缓存 7 天，失败冷却 5 分钟。

## 接口与测试

- `GET /api/musical`：今天；可选 `date=YYYY-MM-DD` 或兼容旧版 `offset=-1`。
- `POST /api/random`：自由抽取，不改变今日结果。
- `GET /api/details?id=en:页面ID`：当前资料缓存及加载状态。
- `GET /api/catalog`：规模、更新时间、同步进度和本机今日日期。
- `POST /api/catalog/refresh`：启动后台更新（60 秒内不重复启动）。

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
# 不传网址时，Flask 测试自行启动临时服务器并使用独立数据库。
.venv\Scripts\python.exe build_site.py
.venv\Scripts\python.exe -m pip install playwright
.venv\Scripts\python.exe -m playwright install chromium
.venv\Scripts\python.exe tests/browser_smoke.py
.venv\Scripts\python.exe tests/site_smoke.py
```

测试覆盖不重复抽取、所有候选可达、跨实例持久化、并发同日一致性、无网络首屏、错误日期、更新失败回退、分页去重、中文来源与英文回退，以及桌面和移动端交互。统计检验不能证明随机源的物理随机性；实现直接使用系统随机源，而不是手写伪随机公式。

## 数据来源与重建

### 可移植静态构建

从本仓库检出已核对的提交，确认工作区干净。以下命令在已安装依赖的虚拟环境中使用 POSIX shell 执行。

```sh
sha=$(git rev-parse HEAD)
python build_site.py --target github --output dist/github
python build_site.py --target personal --output dist/personal
python scripts/verify_build.py dist/personal --target personal --source-sha "$sha"
```

personal 产物可整体挂载到 `/spinningtop/`，本阶段尚未部署。原 GitHub Pages 的 `.html` 永久链接保持不变；personal 使用无扩展名 canonical。不同域名的历史记录各自保存，不进行同步。Flask 可通过 `SPINNINGTOP_TARGET=personal` 选择公开候选链接，仍能离线保存本地卡片。产物清单、源码归属、路由、CSP、404 与资源限制见[集成契约](docs/deployment-integration.md)，双目标结果见[验收记录](docs/portable-deployment/verification.md)。

当前片库与摘要快照日期、条目数量、抓取命令和许可证边界见 [docs/data-provenance.md](docs/data-provenance.md)。运行 `python scripts/validate_catalog.py` 会在不联网的情况下检查重复 ID、重复 Wikipedia 页面 ID、标题冲突、缺失的摘要记录和来源链接。摘要记录存在时，正文仍可能为空。`data/runtime/` 与 SQLite 数据库属于本机运行数据，不应提交到 Git。

## 参与开发与反馈

- 开发、数据变更规范和测试命令见 [CONTRIBUTING.md](CONTRIBUTING.md)。
- GitHub Issues：可复现 bug 与范围明确的功能请求。
- Discord：[加入社区](https://discord.gg/wA2xy6VPK)，用于快速交流、设计讨论与早期反馈；不是 SLA 支持渠道。
- Security：按 [SECURITY.md](SECURITY.md) 私下报告，不要开公开 Issue。
- Release 使用与项目当前 CHANGELOG 兼容的 SemVer/tag 习惯；维护者负责发布与 Pages 部署。

## 许可

程序代码为 [AGPL-3.0](LICENSE)。附带 Wikipedia 文字摘要按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 使用；为截短摘录，原条目和贡献者历史可通过每条 `intro_source` 链接访问。摘要数据文件包含许可说明。图片未打包下载，其各自许可、作者与使用条件见 `image_source` 文件页面，可能涉及非自由图片。算法插画是程序输出，不能署名成维基原图。代码许可不替代内容本身的许可。网页不再提供下载本地版按钮；本地运行方法仍在本文。
