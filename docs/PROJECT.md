# daze.su 项目进度与摘要

> 快照时间：2026-12-05 · 状态：本地全部跑通，未上线到真域名

## 一句话

把原来散落的博客（noob.daze.su）、memos（本机 5230）、图床、资源区，收进 `daze.su` 一个门户；全静态，服务器只跑 Caddy。

## 已完成

| 项目 | 本地路径 | 仓库 | 状态 |
| --- | --- | --- | --- |
| daze 主站 | `C:\Users\marisad\Desktop\myblog\daze` | https://github.com/pilliaredrw/daze（公开） | 本地构建通过，未部署 |
| daze-pic 图床 | `C:\Users\marisad\Desktop\myblog\daze-pic` | https://github.com/pilliaredrw/daze-pic（公开） | 脚本与画廊页就绪，未部署 |
| daze-drive 资源区 | `C:\Users\marisad\Desktop\myblog\daze-drive` | https://github.com/pilliaredrw/daze-drive（私有） | 脚本与清单格式就绪，未部署 |

主站实况：

- 三栏门户（左栏头像/快捷入口 · 中栏公告+博文+碎片 · 右栏标签/归档/友链/统计）
- 构建期聚合：`scripts/fetch_feeds.py` 拉 `noob.daze.su/rss.xml` + 读 `../memos/data/memos_prod.db`
- 当前数据：**38 篇博文、65 条 memos**（只取 `PUBLIC` 且未归档）
- 明暗主题（`?theme=dark` 可强制）、`/rss.xml`、`/about`、`/files`（空态已接 manifest）、`/gallery`、`/tools`、`/guestbook` 占位
- 截图在 `daze/docs/preview-*.png`

其它已上线/已就绪的部分（同一条链路上）：

- `demo.daze.su`：Edge Monitor 演示（Caddy + 两个容器，香港 47.76.32.149，自签名与 LE 证书都已通）
- memos：本机 `C:\Users\marisad\Desktop\myblog\memos`，计划任务 `Memos`，隐藏窗口，`127.0.0.1:5230`
- 博客：`noob.daze.su`（Vercel），仓库 `pilliaredrw/vercel-blog` 私有

## 关键命令

```powershell
cd C:\Users\marisad\Desktop\myblog\daze
npm run fetch     # 更新 feed.json（需要 memos 在跑）
npm run dev       # http://127.0.0.1:4321
npm run build     # dist/
npm run preview   # 预览 dist
```

图床上传：`python scripts\upload.py 图片.png --album 2026-12`
资源上传：`python scripts\upload.py 文件.pdf --category 电子书 --desc "作者/版本"`

## 未完成 / 下一步

1. **部署到真域名**（半小时）：需要 Cloudflare 两条 A 记录 `daze.su`、`pic.daze.su` → `47.76.32.149`（灰云）；然后 `dist/` 同步到 `/var/www/daze`，`/srv/files` 与 `/srv/pic` 建目录，Caddy 片段见各仓库 `Caddyfile.*`
2. **内容做厚**：`/notes` 页（memos 按标签聚合）、`/tools` 第一个纯前端工具、`/files` 填真实条目
3. **D4 桌宠**：暂缓；方案已定 2D Canvas（~80KB，`client:idle`），升级路径 Live2D
4. **后端插槽**（远期）：FastAPI + SQLite 放 `/api/*`（留言板、B 站/TikTok 解析），管理端只走 SSH 隧道

## 环境与坑

- Node v22.12.0，npm 10.9.0；Astro 5.18.2（`undici@8.14` 要求 node ≥22.19，仅告警，构建正常）
- 本机 Python：`C:\Program Files\Python312\python.exe`；Pillow 用于 webp 转换
- PowerShell 5.1 读 UTF-8 文件要 `-Encoding utf8`；控制台 GBK 打印 emoji 会炸
- 本机 DNS 被代理污染：查真实解析用 DoH（`cloudflare-dns.com/dns-query`）
- 服务器：Ubuntu 24.04.2，2C2G/40G，Caddy 已装，`/srv` 尚需建 `pic`、`files`
- 上传鉴权 = SSH 私钥（`~/.ssh` 里已有可用密钥），服务器不开放任何上传端口

## 时间线（本阶段）

| 时间 | 事 |
| --- | --- |
| 2026-12-04 | 香港轻量云采购（¥56/月）、探针演示环境部署、demo.daze.su 上线 |
| 2026-12-04 | memos 迁到 Windows 常驻（26.11.3，旧库 0.26.5 经 v0.31.0 两跳迁移） |
| 2026-12-04 | 从 memos 整理出六篇博文并发布 |
| 2026-12-05 | 定主站方案；建 daze / daze-pic / daze-drive 三项目并推 GitHub |
