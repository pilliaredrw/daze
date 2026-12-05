# daze.su

个人门户站点。把散落的东西收到同一个门口：

| 来源 | 地址 | 在本站的角色 |
| --- | --- | --- |
| 博客 | https://noob.daze.su | 长文信息流（构建期拉 RSS） |
| memos | memos.daze.su | 碎片信息流（构建期读公开只读 API） |
| 图床 | https://pic.daze.su | 画廊（见 daze-pic） |
| 资源 | https://daze.su/files | 文件清单（见 daze-drive） |

![首页](docs/preview-light.png)

## 本地跑

```bash
npm install
npm run fetch     # 拉 RSS + 读 memos 库，生成 src/data/feed.json
npm run dev       # http://localhost:4321
npm run build     # 产物在 dist/
```

`npm run fetch` 需要 Python 3.9+（只用标准库），以及 memos 在跑：

- RSS 默认 `https://noob.daze.su/rss.xml`，可用 `BLOG_RSS` 覆盖
- memos 库默认 `../memos/data/memos_prod.db`，可用 `MEMOS_DB` 覆盖
- 任一路失败都**不会**覆盖已有的 `feed.json`，站点继续用上次数据构建

## 结构

```
scripts/fetch_feeds.py     构建期聚合：RSS + memos 公开 API → src/data/feed.json
src/data/site.json         站点配置（简介、导航、友链）
src/data/feed.json         生成物（已提交，保证无网络也能构建）
src/pages/                 首页 / 关于 / 资源 / 画廊 / 工具 / 留言板 / rss.xml
src/components/            左右栏、文章卡片、碎片卡片
src/styles/global.css      明暗两套 CSS 变量
```

## 部署

本地 `npm run build` → 同步 `dist/` 到 `/var/www/daze`，Caddy 静态托管。
站点不需要任何常驻进程；`/f/*` 反代到 `/srv/files`（见 daze-drive）。

## 说明

- 主题：右上角「夜/日」切换，默认跟随系统，也可以 `?theme=dark` 强制。
- 数据源里的 memos 只取 `PUBLIC` 且未归档的条目。

![暗色](docs/preview-dark.png)
