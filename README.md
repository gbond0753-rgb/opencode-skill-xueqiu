# opencode-skill-xueqiu

A股主板低价短线 3 日主线跟随策略 — 用于 [opencode](https://opencode.ai) 的 skill 包。

## 策略简介

- **标的**: A股主板（000/001/002/600/601/603/605），排除科创/创业板/北交所
- **价格**: 偏好 5-25 元，不超过 30 元
- **周期**: 1-3 日短线
- **仓位**: 1 万小账户，1 主攻 + 1 备选
- **核心**: 游资方向 + 行业龙头 + 短线题材扩散

## 安装

```bash
# 克隆到 opencode skills 目录
git clone https://github.com/gbond0753-rgb/opencode-skill-xueqiu.git
# 或将目录拷贝到 ~/.config/opencode/skills/xueqiu/
```

## 文件结构

```
opencode-skill-xueqiu/
├── SKILL.md                    # 策略完整文档
├── scripts/
│   └── fetch_data.py           # 数据爬取脚本 (腾讯/东财/新浪)
└── agents/
    └── openai.yaml             # LLM agent 配置
```

## 数据脚本用法

```bash
python scripts/fetch_data.py stock 600519          # 个股行情
python scripts/fetch_data.py stocks 600519 000858  # 批量行情
python scripts/fetch_data.py longhu --date 2026-06-24  # 龙虎榜
python scripts/fetch_data.py sector --top 10       # 行业板块涨幅
python scripts/fetch_data.py limitup               # 涨停板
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
