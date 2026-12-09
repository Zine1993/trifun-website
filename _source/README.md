# trifun 官网

个人项目资料站，沿用原站 HTML、CSS、项目图片和移动导航。Python 3 标准库在发布前生成完整 HTML。规范域名统一读取 CNAME。工作区内的 dist 是可部署网站。

## 构建与预览

```sh
python3 tools/build.py
python3 tools/check_content.py
python3 tools/preview.py --port 8080
```

打开 http://127.0.0.1:8080/ 。预览器支持深层网址、旧 .html 页面、真实 404。静态主机需支持把无扩展名请求解析为同名 HTML，或解析目录首页。介绍页规范地址带尾斜杠，政策、协议、支持及删除页规范地址无尾斜杠。GitHub Pages 的 .html 和带尾斜杠的兼容入口均可直接读正文，各页声明相同的规范地址。

## 目录与路由

| 文件或目录 | 用途 |
| --- | --- |
| CNAME | 正式域名 |
| content/site.json | 首页收录顺序、主推作品、工作室联系人和公开资源清单 |
| content/projects/<slug>/project.json | 独立显示名、简介、可验证链接、实际存在的文档及来源 |
| content/projects/<slug>/ | 项目专属正文；overview.html 为介绍补充，visual.html 为可选图片 |
| content/website-privacy.html | 官网英文隐私说明，与产品政策分别保存 |
| templates/、site.js、styles.css | 页面框架、首页、浏览器交互及样式 |
| legacy/ | 已被 App 或其他服务引用的旧文件，按原路径发布 |
| tools/source-hashes.json | 从原产品站正文提取的校验指纹；只有经确认的政策修订才应更新 |
| MIGRATION.md | 逐项迁移表、资料疑点、商店与 App 的后续清单 |

| 归属 | 已实现的规范路由 |
| --- | --- |
| 工作室 | /、/privacy |
| PetCrossStitch | /petcrossstitch/、/petcrossstitch/privacy、/petcrossstitch/support |
| Narraia | /narraia/、/narraia/privacy、/narraia/terms、/narraia/support、/narraia/delete-account |
| Blocks & Worms | /blocks-and-worms/、/blocks-and-worms/privacy、/blocks-and-worms/support、/blocks-and-worms/delete-account |

公开页面可直接读取。所有公开页面仅提供英文。旧链接的 lang 查询参数不影响页面内容。

## 发布

正式站使用 Zine1993/trifun-website 的 GitHub Pages，main 根目录提供发布文件。源工程副本放在仓库的 _source/ 目录，GitHub Pages 的默认 Jekyll 构建会排除这个目录。根目录保留实际服务的旧路径与 app-ads.txt。

1. 在工作区根目录运行构建与校验。若从正式仓库开始维护，先进入 _source/ 执行相同命令。
2. 将 dist/ 内的文件按相对路径同步到正式仓库根目录，连同 _source/ 中修改的维护文件一同提交。发布前检查 diff 和旧入口。不要使用会清空仓库根目录或影响独立旧页面的全量删除同步。
3. 推送 main 后等待 Pages 部署成功；对正式域名首页、产品深链、带尾斜杠入口、App 旧地址、app-ads.txt 及不存在的页面分别验证响应状态和正文。回滚可还原本次发布提交。
4. 自定义域名维持 trifun.top。2026-12-08 查询的权威 NS 为 launch1.spaceship.net、launch2.spaceship.net，根域 A 记录为 185.199.108.153 至 185.199.111.153。当前账号的 Cloudflare Pages 项目清单中没有此官网。沿用 GitHub Pages 无需改 NS 或添加 Cloudflare DNS 记录。

## 新增项目

1. 在 content/projects/ 下创建稳定的小写英文 slug 目录，添加 project.json。参照现有项目设置 slug、name、summary、tagline。可选的 icon、category、pitch 分别用于产品图标、类型和作品卡片说明。主推作品由 content/site.json 的 featured 指定。显示名称可以单独修改。links 只列已确认的产品或商店入口，缺少时省略。App Store 和 Google Play 链接可分别设置 store 为 app-store 或 google-play，首页及详情页自动使用对应官方徽章。
2. 添加 overview.html，按需添加 visual.html 并在 content/site.json 的 assets 中登记本地图片。视觉素材可省略。
3. 将已有原文分别保存为 HTML 片段，按实际资料在 pages 中登记 privacy、terms、support、delete-account。每个正文包含自己的标题。支持与政策片段使用 {{contact}} 引用 content/site.json 中的统一联系邮箱，可用于正文及 mailto 链接。原文不要包含站点外壳或追踪脚本。若有原站地址，在 originals 中记录。
4. 经确认收录后，将 slug 加入 content/site.json 的 projects 数组，构建会自动生成首页卡片、详情、同项目导航和已有文档路径。
5. 对照原文、日期和来源核验新增页面，有需长期防回归的原文时在 tools/source-hashes.json 中登记其原始正文指纹。构建后按上述流程验证及发布。
