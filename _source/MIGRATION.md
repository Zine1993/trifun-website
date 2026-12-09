# trifun 官网迁移记录

核对日期为 2026-12-08。现有官网仓库为 Zine1993/trifun-website，本工作区是静态文件副本。首次整理收录 PetCrossStitch 与 Narraia。2026-12-09 按开发者要求增列 Blocks & Worms。下表的新路径均相对于 https://trifun.top 。

| 归属 | 旧地址 | 目标路径 | 内容与旧入口处理 |
| --- | --- | --- | --- |
| 官网 | /、/index.html、/#top、/#projects、/#games、/#studio、/#contact | / | 保留首页及锚点 |
| 官网 | /privacy.html、/privacy | /privacy | 同一份中英文网站说明，保留原日期与托管方，只统一品牌大小写和导航 |
| PetCrossStitch | /#petcrossstitch | /petcrossstitch/ | 首页保留可定位的项目卡片和详情入口 |
| PetCrossStitch | https://petcrossstitch.us.ci/privacy/ | /petcrossstitch/privacy | 保留线上英文正文。原站继续提供可读版本 |
| PetCrossStitch | https://petcrossstitch.us.ci/support/ | /petcrossstitch/support | 保留线上售后说明与邮箱。订单和客服操作在产品站完成 |
| Narraia | /#narraia | /narraia/ | 首页保留可定位的项目卡片和详情入口 |
| Narraia | https://narraia.cn.mt/legal/privacy.html | /narraia/privacy | 保留英文及繁中文本、日期和原邮箱 |
| Narraia | https://narraia.cn.mt/legal/terms.html | /narraia/terms | 保留英文及繁中文本、生效日期和原邮箱 |
| Narraia | https://narraia.cn.mt/legal/delete-account.html | /narraia/delete-account | 保留两种语言的 App 内删除路径、邮件流程和时限 |
| Narraia | 产品站及政策页联系邮箱 | /narraia/support | 整理原产品客服与删除入口 |
| Opposite Go | /opposite-go-privacy.html | 原路径 | 从正式仓库原样复制并保留，不增加首页条目 |
| Blocks & Worms | /blocks-and-worms-privacy.html | /blocks-and-worms/privacy | 保留原路径与原文件，新页复用原文 |
| Blocks & Worms | /blocks-and-worms-data-deletion.html | /blocks-and-worms/delete-account | 保留原路径与原文件，新页互链至本项目政策 |
| 官网广告声明 | /app-ads.txt | 原路径 | 保留正式仓库文件 |

Narraia 旧 .html 链接在原平台跳至对应的无扩展名地址，两个入口均需保留。旧域名由各产品维护，官网 301 规则无法作用于其他域名。新版上线后，先在旧政策页增加对应新地址，并保留原文。只有两个域名下业务均无需依赖旧页面中的操作时，再考虑在原平台设置逐条永久重定向。PetCrossStitch 产品站仍提供订单、客服、统计授权设置。通用 /terms、/privacy-policy 和 /privacy-policy.html 在正式站核对为 404，保持未找到。

## 待核资料

- PetCrossStitch 暂无已确认的独立用户协议、账号删除说明。原隐私和售后正文未标政策日期。原站客服地址 crazyrabbittnow@gmail.com 比 Narraia 的 crazyrabbitnow@gmail.com 多一个 t，官网联络地址为 crazyrabbit@gmail.com。三个拼写沿用各自来源，邮箱收件能力未经送信测试。
- Narraia 原协议具体描述 Google Play 购买及退款，原隐私还涉及 iOS 购买。两份正式正文按原文保留，请产品方核对协议是否需要更新。Apple 公开目录以包名 com.narraia.ai 在美国、台湾地区查到 Narraia（ID 6842821728），中国大陆目录结果为 0。2026-12-09 已核实美国 App Store 商品页，并加入首页及 Narraia 详情页。
- Narraia 原产品网址已改为介绍页，网页版阅读已关闭。PetCrossStitch 已有支付和订单恢复流程。首页旧的网页版阅读和免费测试标签均撤下。

## 外部入口

| 管理位置 | 需处理的事项 |
| --- | --- |
| Google Play Console · Narraia | 正式新地址验证后，将隐私政策和账号删除网址分别指向 /narraia/privacy、/narraia/delete-account，核对开发者支持入口 |
| App Store Connect · Narraia | 核实当前商店字段及适用地区，更新隐私政策 URL、技术支持 URL；若已有自定义协议链接，核对其用途后再调整 |
| Narraia App | lib/core/widgets/legal_links.dart 仍打开 narraia.cn.mt/legal/ 下的隐私和协议。新版本可更新链接；保留旧版本及账号删除流程 |
| PetCrossStitch 产品站 | 保留订单、报告问题及聊天入口。在已有隐私与售后页增加新地址链接；无需改订单后台 |
| 原产品官网 | 保留旧域名和原路径，按上表补充新链接；商店后台与产品代码不在本次本地改动内 |
