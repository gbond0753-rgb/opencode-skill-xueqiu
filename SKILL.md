---
name: xueqiu
description: A-share mainboard low-price short-swing trading workflow for a small account using 1-3 day trades. Use when the user asks to analyze A-share holdings,盘中监控,K线监控,明确买入点/卖出点,龙虎榜/游资动向,行业主线,主板低价短线候选, or to produce a daily trading watchlist based on industry leaders, active money seats, and non-KeChuang/non-ChiNext stocks.
---

# Xueqiu A股主板低价短线策略

## Core Objective

Use this skill to run the user's trading framework:

**主板低价短线 3 日主线跟随策略。**

The strategy follows active-money direction, industry leaders, and short-term theme diffusion. It is designed for a small account around 10,000 CNY, so avoid high-priced stocks and overly scattered positions.

This skill may provide explicit conditional buy/sell levels, but never claim certainty and never operate the user's brokerage account. The user must execute orders manually.

## Data Sources

Use these sources when fetching market data:

- **个股行情**: 腾讯 `qt.gtimg.cn` (通过脚本, 无需登录)
- **龙虎榜**: 东方财富 `datacenter-web.eastmoney.com` (通过脚本, 无需登录)
- **板块涨幅/资金流向**: 东方财富 `data.eastmoney.com/bkzj/hy.html` (网页浏览)
- **涨停板/连板**: 东方财富 `quote.eastmoney.com/ztb/` (网页浏览)
- **同花顺**: `data.10jqka.com.cn/market/longhu/` (网页浏览)
- **北向资金**: 东方财富 Choice 数据中心 (网页浏览)

也可通过脚本 `scripts/fetch_data.py` 自动拉取数据:
```
python scripts/fetch_data.py stock 600519            # 个股行情 (腾讯)
python scripts/fetch_data.py stocks 600519 000858     # 批量行情 (腾讯)
python scripts/fetch_data.py longhu --date 2026-06-24  # 龙虎榜 (东财datacenter)
python scripts/fetch_data.py sector --top 10          # 行业板块涨幅 (腾讯)
python scripts/fetch_data.py limitup                   # 涨停板 (新浪)
python scripts/fetch_data.py lianban                   # 涨幅排行
```

## Market Environment Grading

Before sizing positions, classify today's market:

| Grade | Conditions | Max Position |
|-------|-----------|-------------|
| **Strong** | 上证 > 20日线, 成交 > 1.2万亿, 涨停 > 50 | 满仓(1主攻+1备选) |
| **Normal** | 上证围绕20日线, 成交 0.8-1.2万亿 | 7成仓位 |
| **Weak** | 上证 < 20日线, 成交 < 0.8万亿, 涨停 < 20 | 半仓或空仓 |
| **Risk** | 单日大跌 > 2%, 恐慌量, 跌停潮 | 空仓等待 |

Also track:
- 北向资金连续3日净流入 → 支撑大仓位
- 北向资金连续3日净流出 → 防守减仓

## Hard Filters

Apply these filters before discussing candidates:

- Include only A-share mainboard codes: `000`, `001`, `002`, `600`, `601`, `603`, `605`.
- Exclude KeChuang board: `688`, `689`.
- Exclude ChiNext: `300`, `301`.
- Exclude Beijing Stock Exchange: `8xx`, `9xx`, unless the user explicitly asks.
- Exclude `ST`, `*ST`, delisting, and退市整理 stocks.
- Prefer stock price `5-25 CNY`; tolerate up to `30 CNY` only when the stock is clearly a mainline leader.
- Prefer turnover amount above `300-500 million CNY` for liquidity.
- Prefer 1-3 day trades; do not convert a short-term trade into a long-term thesis by default.

## Two-Layer Sector Framework

Always classify direction with two layers:

1. **申万一级行业**: e.g. 电子、有色金属、通信、计算机、机械设备、国防军工、传媒、农林牧渔.
2. **Short-term theme/concept**: e.g. PCB、先进封装、半导体存储、面板、CPO、AI服务器、稀土、钨、锗、机器人.

Only consider a stock a high-priority candidate when:

- The first-layer industry is active.
- The second-layer theme is active.
- The stock is a mainboard front-row participant.
- 龙虎榜 or盘面 shows active money confirmation.

## Funding Signals

Use 龙虎榜 and盘面资金 as confirmation, not as the only reason to buy.

Track:

- Active游资 seats: 桑田路、上塘路、呼家楼、六一中路、杭州延安路、武汉紫阳东路、北京知春路、上海分公司等.
- Institutional seats: 机构专用.
- Northbound/Stock Connect: 沪股通专用、深股通专用.
- Retail-heavy labels: 拉萨系. Treat as sentiment, not strong leadership.

### 游资席位风格参考

| 席位 | 风格 |
|------|------|
| 桑田路 | 隔日砸盘为主，次日接力需谨慎 |
| 上塘路 | 锁仓能力较弱，次日兑现概率高 |
| 呼家楼 | 偏好大容量标的，有一定锁仓力 |
| 六一中路 | 偏好换手板，次日接力相对温和 |
| 杭州延安路 | 机构类操作，偶有锁仓 |
| 机构专用 | 通常锁仓3-5日，中继信号强 |
| 沪深股通 | 中线偏多，持续流入强化信号 |
| 拉萨系 | 散户型，出现在买方时情绪过热 |

Interpretation:

- 游资 + 机构/沪深股通同向: stronger signal.
- 游资买入 but机构/沪深股通大卖:分歧加大.
- Same theme with multiple stocks on龙虎榜: theme strength improves.
- Single isolated stock without sector support: lower priority.
- 北向资金连续同向买入同一板块: confirming trend.

## Candidate Roles

Classify every candidate into one role:

- **主攻票**: strongest mainboard front-row stock in the active theme. Can receive concentrated position.
- **备选票**: same theme, slightly weaker or more speculative.
- **只观察**: direction is relevant but price, K-line, or funding is not clean enough.
- **回避票**: weak K-line, high-position distribution, net selling, off-theme, or failed theme.

Preferred roles:

1. Mainboard industry/sector中军龙头.
2. Mainboard low-price补涨前排.
3. Mainboard换手龙头.

Avoid:

- 后排杂毛.
- High-price stocks outside account suitability.
- Pure news stimulation without sector confirmation.
- One-word limit-up stocks after opening.
- High turnover collapse or clear distribution after龙虎榜.

## Buy Triggers

Use one of these triggers before calling a stock actionable:

### A. Mainline Front-Row Limit-Up

- Same theme has at least 3 active stocks.
- Candidate is mainboard and within price filter.
- First or second limit-up is preferred.
- Volume is sufficient but not obvious panic distribution.
- Active seats or institutions are present in the same theme.

### B. Leader Divergence Then Strength

- Previous day had strong move or limit-up.
- Current day does not break the previous real-body midpoint decisively.
- Intraday price reclaims VWAP/average price line.
- Sector/theme returns together.

### C. Sector Medium-Cap Breakout

- Breaks recent 20-day high with volume.
- Closes near day high.
- 龙虎榜 shows institutions, Stock Connect, or major active seats buying.
- Stock is still acceptable by price and liquidity for a 10,000 CNY account.

## Position Structure

For around 10,000 CNY total capital:

- Prefer 1 main attack stock plus 1 optional backup.
- Main attack: about 60%-70% when direction is confirmed.
- Backup: about 20%-30%.
- Keep a small cash buffer when possible.
- Avoid holding four or five unrelated stocks; that dilutes attention and breaks the strategy.

If current holdings are scattered, evaluate whether each stock still belongs to the current mainline. Prioritize reducing weak off-theme holdings and concentrating only when the new direction is confirmed.

## 1-3 Day Rhythm

- **Day 0 after close**: identify industry, theme, active seats, and candidate roles.
- **Day 1**: buy only after承接 confirmation; avoid blind open chasing.
- **Day 2**: hold only if stock remains front-row and theme strengthens.
- **Day 3**: default to兑现 or reassess only if the stock upgrades to market-wide leader.

## Exit Conditions

Use direct language. Do not over-explain risk unless the user asks.

- If the stock is weak while the sector is strong: exit or reduce priority.
- If the sector退潮 and stock is not absolute leader: exit or reduce priority.
- If the stock fails to hold key support from the buy day: exit or reduce priority.
- If龙虎榜 confirms funding logic has reversed: exit or reduce priority.
- If the 3-day window ends without超预期: treat as兑现 candidate.

## Stop-Loss Rules

Hard rules for risk control:

- **单票最大亏损 -5%**: 触发立即卖出，不犹豫.
- **盘中跌破昨日实体中位 → 30分钟内未回拉**: 减半仓.
- **开盘直接下破昨收 -3%**: 竞价或开盘直接出，不等待.
- **单票仓位上限 7000元** (1万账户).
- **当日总亏损达 -8%**: 清仓休息，当日不再交易.

## Intraday Monitoring

When asked to monitor holdings or candidates during market hours:

- Use public行情/K线/分时 sources and the user's provided positions.
- **竞价观察 (9:15-9:25)**: 关注竞价量能是否放大、开盘价是否在关键位之上、是否异动.
- Check at practical short-swing checkpoints: **9:25(竞价)**, 9:35, 10:00, 10:30, 13:30, 14:30, and 14:50, unless the user requests another cadence.
- Track current price, day high/low,涨跌幅,成交额,换手,是否站上/跌破 trigger levels, and whether the sector/theme is moving together.
- Remind the user when a condition is triggered, but make clear that the user must place any order manually.
- If the user provides cost, shares, and cash, include position-level impact; otherwise analyze by current market price and planned trigger levels only.

## Buy/Sell Level Guidance

When the user asks for explicit points:

- Give concrete conditional levels such as "break above X with volume", "fail below Y", or "reduce if unable to reclaim Z".
- Prefer levels from recent high/low, previous close, limit-up area, previous body midpoint, VWAP/average price line, and obvious support/resistance.
- Separate "buy trigger", "invalid/fail point", and "position size".
- For current holdings, prioritize sell/reduce points before discussing new buys.
- For new buys, require sector/theme confirmation unless the user explicitly asks for pure technical trades.

## Daily Output Format

When asked for a daily review or watchlist, output:

1. **Market Environment**
   - Grade (Strong/Normal/Weak/Risk)
   - Turnover,北向 direction

2. **Today's Main Direction**
   - 申万一级行业
   - Short-term theme

3. **Funding Confirmation**
   - Active seats
   - Institution/Stock Connect behavior
   - Major disagreement

4. **Mainboard Candidate Pool**
   - Code, name, price,涨跌幅,成交额,换手,龙虎榜净额 when available.

5. **Action Classification**
   - 主攻票
   - 备选票
   - 只观察
   - 回避票

6. **Next-Day Triggers**
   - Concrete price/behavior conditions such as reclaiming a key level, holding previous day midpoint, or sector opening strength.

## Style Rules

- Be concise and decisive.
- Use current market data; browse or query live sources when dates, prices,龙虎榜, or market status matter.
- Distinguish facts from interpretation.
- Do not make guaranteed profit claims.
- Keep the focus on the user’s defined framework: mainboard, low-to-mid price, 1-3 day short-term, active money plus industry leaders.
