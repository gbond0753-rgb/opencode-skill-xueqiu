# opencode-skill-xueqiu

A股主板低价短线 3 日主线跟随策略 — 适用于各类 AI 编程助手（opencode / Claude / Cursor / Windsurf 等）。

## 策略简介

- **标的**: A股主板（000/001/002/600/601/603/605），排除科创/创业板/北交所
- **价格**: 偏好 5-25 元，不超过 30 元
- **周期**: 1-3 日短线
- **仓位**: 1 万小账户，1 主攻 + 1 备选
- **核心**: 游资方向 + 行业龙头 + 短线题材扩散

## 安装到 AI 工具

### opencode

```bash
git clone https://github.com/gbond0753-rgb/opencode-skill-xueqiu.git ~/.config/opencode/skills/xueqiu/
```

在对话中调用：`@xueqiu 给我汇报` 或 `@xueqiu 分析龙虎榜`

### Claude / Cursor / Windsurf / 其他 AI 编程助手

将仓库文件放入项目目录，或直接在对话开始时粘贴 `SKILL.md` 内容作为 system prompt，即可让 AI 遵循该策略框架进行分析和操盘建议。

## 自然语言用法示例

以下指令可直接在 AI 对话中使用：

| 场景 | 指令 |
|------|------|
| 盘后复盘 | "调用 xueqiu 策略给我汇报今日市场" |
| 龙虎榜分析 | "分析今日龙虎榜数据，筛选主板候选标的" |
| 盘中监控 | "监控我的持仓，检查是否触发卖出条件" |
| 选股 | "按主板低价短线策略筛选今日涨停板中的候选票" |
| 买入分析 | "分析 XX 股票是否符合买入条件，给出价格和仓位建议" |
| 卖出分析 | "XX 股票当前成本 XX 元，是否该卖出？" |
| 板块分析 | "今日哪些行业板块有资金流入，短线主线的方向是什么？" |

## 文件结构

```
opencode-skill-xueqiu/
├── SKILL.md                    # 策略完整文档（核心，可作 AI system prompt）
├── scripts/
│   └── fetch_data.py           # 数据爬取脚本 (腾讯/东财/新浪)
└── agents/
    └── openai.yaml             # opencode agent 配置
```

## 数据脚本用法

```bash
python scripts/fetch_data.py stock 600519          # 个股行情 (腾讯)
python scripts/fetch_data.py stocks 600519 000858  # 批量行情 (腾讯)
python scripts/fetch_data.py longhu --date 2026-06-24  # 龙虎榜 (东财)
python scripts/fetch_data.py sector --top 10       # 行业板块涨幅 (腾讯)
python scripts/fetch_data.py limitup               # 涨停板 (新浪)
python scripts/fetch_data.py lianban               # 涨幅排行
```

## 市场环境分级

| 等级 | 条件 | 仓位 |
|------|------|------|
| 强势 | 上证 >20日线, 成交 >1.2万亿, 涨停 >50 | 满仓 |
| 正常 | 上证围绕20日线, 成交 0.8-1.2万亿 | 7成 |
| 弱势 | 上证 <20日线, 成交 <0.8万亿 | 半仓或空仓 |
| 风险 | 单日大跌 >2%, 跌停潮 | 空仓 |

## 风控规则

- 单票最大亏损 -5%
- 单票仓位上限 7000 元
- 当日总亏损达 -8% 清仓休息

## 免责声明

本策略仅用于个人学习和研究，不构成任何投资建议。股市有风险，投资需谨慎。
