# product-price-compare

一个给 AI 读的商品比价 Skill。输入商品名称或型号，输出京东、天猫、淘宝、拼多多、唯品会、抖音商城、苏宁等平台的同款比价表，附带直达购买链接。

## 它是什么

Skill 不是爬虫程序，而是一份放在仓库里的 `SKILL.md` 说明书。AI 识别到「比价」类请求时读取这份说明书，按里面写的步骤调用数据工具、对齐同款规格、生成表格。仓库里的 `scripts/` 和 `references/` 是可选辅助。

## 目录结构

```
product-price-compare/
├── SKILL.md                    # 必需：触发条件 + 工作流 + 输出模板
├── scripts/
│   └── format_compare.py       # 可选：直接读取接口返回 JSON，自动单列海外版/内购/教育优惠/礼盒装/预售/异色及苹果笔记本混搭标题并标出最低价
├── references/
│   └── data-sources.md         # 可选：数据源说明与口径限制
├── README.md                   # 安装与使用说明
└── LICENSE                     # MIT 许可
```

## 安装

把仓库克隆到你的 AI 工具读取 Skill 的目录。以 WorkBuddy 为例：

```bash
git clone https://github.com/lang-12u/product-price-compare.git
cp -r product-price-compare ~/.workbuddy/skills/
```

其他支持 Skill 的工具，把整个文件夹放进对应的 `skills/` 目录即可。安装后重启会话，直接说「帮我比一下戴森 HD15 吹风机」就会触发。

## 怎么用

安装并重启会话后，直接在对话里说出商品名或型号即可，不需要任何命令。

示例：

```text
帮我比一下戴森 HD15 吹风机
比一下 iPhone 16 Pro 256G 原色钛金属，要国行官方正品，带链接
帮我查一下小米扫拖机器人 X20 Pro 哪个平台最便宜，要能直接买的链接
刚才那款最低价是哪个店？京东和天猫差多少
```

触发词已写进 `SKILL.md`，出现「比价」「哪个平台便宜」「最低价」「查价格」「多少钱」「price compare」时会自动启用，不用手动指定 Skill 名称。

输出包含：

1. 基准商品主图（同款可比最低价条目）
2. 同款可比报价表，每行带缩略图、页面价、当前价、历史最低和直达购买链接
3. 已单列条目，海外版、礼盒装、预售、内购、异色等不参与最低价比较
4. 一句话价差结论与数据时效提示

注意：价格非实时，券后价和地区价以商详页结算为准，实际返回哪些平台以当次数据源为准，查不到就写「未查到」。

## 数据现实

- 第一版依赖现成电商数据工具，覆盖多个平台，但**价格非实时**，只覆盖已索引商品。
- 想拿到实时券后价和自己的分销链接，需要进一步申请京东联盟、淘宝客、1688 开放平台等官方 API 资质。
- 不建议用登录态浏览器自动化公开分发，风控和平台改版会让 Skill 很快失效。
- 详见 `references/data-sources.md`。

## 从零建仓推送

```bash
git init
git add .
git commit -m "init: product price compare skill"
git branch -M main
git remote add origin https://github.com/lang-12u/product-price-compare.git
git push -u origin main
```

## 许可

MIT，详见 [LICENSE](LICENSE)。
