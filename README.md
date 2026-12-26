# product-price-compare

一个给 AI 读的商品比价 Skill。输入商品名称或型号，输出京东、天猫、淘宝、拼多多、唯品会、抖音商城、苏宁等平台的同款比价表，附带直达购买链接。

## 它是什么

Skill 不是爬虫程序，而是一份放在仓库里的 `SKILL.md` 说明书。AI 识别到「比价」类请求时读取这份说明书，按里面写的步骤调用数据工具、对齐同款规格、生成表格。仓库里的 `scripts/` 和 `references/` 是可选辅助。

## 目录结构

```
product-price-compare/
├── SKILL.md                    # 必需：触发条件 + 工作流 + 输出模板
├── scripts/
│   └── format_compare.py       # 可选：直接读取接口返回 JSON，自动单列海外版/内购/礼盒装/预售/异色并标出最低价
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

## 使用示例

输入：

```text
帮我比一下戴森 Supersonic HD15 吹风机，要官方正品，带链接
```

输出是「同款可比报价」和「已单列，不参与同款比较」两张表，包含商城、店铺、商品标题、页面价、当前价、历史最低、直达购买链接，并给出价差结论与数据时效提示。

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
