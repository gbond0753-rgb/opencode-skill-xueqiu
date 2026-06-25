"""
雪球 xueqiu 策略 - A股数据获取工具
基于公开 HTTP API，无需登录。

用法:
  python fetch_data.py stock <code>                   个股行情
  python fetch_data.py stocks <code1,code2,...>      批量行情
  python fetch_data.py longhu [--date YYYY-MM-DD]    龙虎榜
  python fetch_data.py sector [--top N]              行业板块涨幅排行
  python fetch_data.py concept [--top N]             概念板块涨幅排行
  python fetch_data.py limitup [--top N]             涨停板统计
  python fetch_data.py lianban [--top N]             连板梯队
"""

import sys
from datetime import date

import requests

HDR = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Referer": "https://quote.eastmoney.com/",
}


def eprint(*a):
    print(*a, file=sys.stderr)


def fmt(v):
    if v is None:
        return "--"
    try:
        v = float(v)
    except (ValueError, TypeError):
        return str(v)
    if abs(v) >= 1e8:
        return f"{v/1e8:.2f}亿"
    if abs(v) >= 1e4:
        return f"{v/1e4:.2f}万"
    return f"{v:.2f}"


def pct(v):
    if v is None:
        return "--"
    try:
        return f"{float(v):+.2f}%"
    except (ValueError, TypeError):
        return str(v)


# ─────────────────────────── 个股行情 (腾讯 qt.gtimg.cn) ───────────────────────────

def parse_tencent(text):
    """Parse qt.gtimg.cn pipe-delimited response into list of dicts."""
    results = []
    for line in text.strip().split("\n"):
        line = line.strip()
        if not line or "=" not in line:
            continue
        # Remove the JS variable wrapper: v_xxx="data";
        raw = line.split("=", 1)[1].strip().strip('"').strip("'")
        parts = raw.split("~")
        if len(parts) < 40:
            continue
        results.append({
            "name": parts[1],
            "code": parts[2],
            "price": parts[3],
            "prev_close": parts[4],
            "open": parts[5],
            "volume": parts[6],     # 成交量(手)
            "amount": parts[37],    # 成交额(万)
            "high": parts[33],
            "low": parts[34],
            "time": parts[30],
            "change": parts[31],    # 涨跌额
            "pct": parts[32],       # 涨跌幅%
            "turnover": parts[38],  # 换手率%
            "pe": parts[39],        # 市盈率
            "amplitude": parts[43], # 振幅%
        })
    return results


def fetch_stock(code):
    if code.startswith(("6", "9")):
        url = f"https://qt.gtimg.cn/q=sh{code}"
    else:
        url = f"https://qt.gtimg.cn/q=sz{code}"
    try:
        r = requests.get(url, headers=HDR, timeout=10)
    except Exception as e:
        eprint(f"请求失败: {e}")
        return []
    return parse_tencent(r.text)


def cmd_stock(code):
    stocks = fetch_stock(code)
    if not stocks:
        print("未获取到行情数据")
        return
    s = stocks[0]
    print(f"{s['name']} ({s['code']})  {s['time']}")
    print(f"最新: {s['price']}    涨幅: {pct(s['pct'])}")
    print(f"最高: {s['high']}    最低: {s['low']}")
    print(f"今开: {s['open']}    昨收: {s['prev_close']}")
    print(f"成交额: {fmt(s['amount'])}    换手: {s['turnover']}%")


def cmd_stocks(codes):
    if isinstance(codes, str):
        codes = [c.strip() for c in codes.replace("，", ",").split(",")]
    mapped = [(f"sh{c}" if c.startswith(("6", "9")) else f"sz{c}") for c in codes]
    url = f"https://qt.gtimg.cn/q={','.join(mapped)}"
    try:
        r = requests.get(url, headers=HDR, timeout=10)
    except Exception as e:
        eprint(f"请求失败: {e}")
        return
    stocks = parse_tencent(r.text)
    if not stocks:
        return
    print(f"{'代码':<10}{'名称':<10}{'最新':<10}{'涨幅':<10}{'成交额':<12}{'换手':<8}")
    print("-" * 60)
    for s in stocks:
        print(f"{s['code']:<10}{s['name']:<10}{s['price']:<10}{pct(s['pct']):<10}"
              f"{fmt(s['amount']):<12}{s['turnover']:<8}")


# ─────────────────────────── 龙虎榜 (东财 datacenter) ───────────────────────────

LONGHU_COLS = (
    "SECUCODE,SECURITY_CODE,SECURITY_NAME_ABBR,TRADE_DATE,EXPLAIN,"
    "CLOSE_PRICE,CHANGE_RATE,BILLBOARD_NET_AMT,BILLBOARD_BUY_AMT,"
    "BILLBOARD_SELL_AMT,BILLBOARD_DEAL_AMT,ACCUM_AMOUNT,CHANGE_TYPE"
)


def fetch_longhu(trade_date=None, page_size=50):
    if trade_date is None:
        trade_date = date.today().isoformat()
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "reportName": "RPT_DAILYBILLBOARD_DETAILS",
        "columns": LONGHU_COLS,
        "pageNumber": 1,
        "pageSize": page_size,
        "sortTypes": -1,
        "sortColumns": "TRADE_DATE",
        "source": "WEB",
        "client": "WEB",
        "filter": f"(TRADE_DATE='{trade_date}')",
    }
    try:
        r = requests.get(url, params=params, headers=HDR, timeout=15)
        data = r.json()
    except Exception as e:
        eprint(f"龙虎榜请求失败: {e}")
        return [], trade_date
    if data.get("code") != 0:
        eprint("龙虎榜 API 异常:", data.get("message", ""))
        return [], trade_date
    return (data.get("result") or {}).get("data") or [], trade_date


def cmd_longhu(trade_date):
    rows, dt = fetch_longhu(trade_date)
    if not rows:
        print(f"无龙虎榜数据 ({dt})")
        return
    print(f"龙虎榜明细 — {dt}")
    print(f"{'代码':<10}{'名称':<10}{'涨跌幅':<10}{'净额':<14}{'成交额':<14}{'说明':<20}")
    print("-" * 78)
    for r in rows:
        code = (r.get("SECURITY_CODE") or "")[:6]
        name = r.get("SECURITY_NAME_ABBR") or ""
        chg = pct(r.get("CHANGE_RATE"))
        net = fmt(r.get("BILLBOARD_NET_AMT"))
        deal = fmt(r.get("BILLBOARD_DEAL_AMT"))
        explain = (r.get("EXPLAIN") or "")[:18]
        print(f"{code:<10}{name:<10}{chg:<10}{net:<14}{deal:<14}{explain:<20}")


# ───────────────────────── 板块排行 (腾讯 qt.gtimg.cn) ─────────────────────────

SW_SECTOR_CODES = {
    "电子": ["399136", "399281"],
    "有色金属": ["399395", "399366"],
    "通信": ["399389"],
    "国防军工": ["399368"],
    "银行": ["399431"],
    "交通运输": ["399433", "399160"],
    "传媒": ["399434", "399397"],
    "农林牧渔": ["399435", "399110"],
    "煤炭": ["399436"],
    "非银金融": ["399437"],
    "电力": ["399438", "399140"],
    "石油石化": ["399439", "399120"],
    "钢铁": ["399440"],
    "医药生物": ["399441", "399386", "399139"],
    "食品饮料": ["399385", "399131"],
    "机械设备": ["399138"],
    "计算机": ["399170", "399239"],
    "房地产": ["399200", "399393"],
    "建筑装饰": ["399150", "399235", "399359"],
    "汽车": ["399432"],
    "环保": ["399358"],
    "新能源": ["399412", "399417"],
    "公用事业": ["399390"],
    "商贸零售": ["399180", "399236"],
    "社会服务": ["399242"],
    "纺织服饰": ["399132"],
    "轻工制造": ["399133", "399134"],
    "基础化工": ["399135"],
    "综合": ["399230"],
}


def fetch_sector_tencent():
    """Fetch 申万行业板块指数 via 腾讯 API."""
    all_codes = list({c for codes in SW_SECTOR_CODES.values() for c in codes})
    batch = ",".join(f"sz{c}" for c in all_codes)
    url = f"https://qt.gtimg.cn/q={batch}"
    try:
        r = requests.get(url, headers=HDR, timeout=10)
    except Exception as e:
        eprint(f"板块数据请求失败: {e}")
        return []
    results = {}
    for line in r.text.strip().split("\n"):
        if "pv_none_match" in line or "=" not in line:
            continue
        parts = line.split("=", 1)[1].strip().strip('"').split("~")
        if len(parts) < 35:
            continue
        results[parts[2]] = {
            "code": parts[2],
            "name": parts[1],
            "price": parts[3],
            "pct": parts[32],
        }
    rows = []
    for sw_name, codes in SW_SECTOR_CODES.items():
        for code in codes:
            if code in results:
                d = results[code]
                d["sw_name"] = sw_name
                rows.append(d)
                break
    rows.sort(key=lambda x: float(x.get("pct", 0) or 0), reverse=True)
    return rows


def cmd_sector(top):
    rows = fetch_sector_tencent()
    if not rows:
        print("板块数据不可用")
        return
    print(f"申万行业板块涨幅 TOP {min(top, len(rows))}")
    print(f"{'行业':<12}{'指数':<14}{'最新':<10}{'涨跌幅':<10}")
    print("-" * 46)
    for d in rows[:top]:
        print(f"{d['sw_name']:<12}{d['name']:<14}{d['price']:<10}{pct(d['pct']):<10}")


def cmd_sector_flow(_top):
    print("板块资金流向暂不可用（东财 push2 接口受限）")


# ─────────────────────────── 涨停板/连板 (新浪API) ───────────────────────────

def fetch_top_gainers(top=50):
    """Fetch top gainers via 新浪 stock list API (by change percent descending)."""
    url = ("https://vip.stock.finance.sina.com.cn/quotes_service/"
           "api/json_v2.php/Market_Center.getHQNodeData")
    params = {
        "page": 1, "num": top, "sort": "changepercent",
        "asc": 0, "node": "hs_a", "_s_r_a": "init",
    }
    try:
        r = requests.get(url, params=params, headers={
            "User-Agent": "Mozilla/5.0",
            "Referer": "https://finance.sina.com.cn/",
        }, timeout=15)
        if not r.text or r.text.strip().startswith("{"):
            return []
        import json as _json
        data = _json.loads(r.text)
        return data
    except Exception:
        return []


def cmd_limitup(top):
    data = fetch_top_gainers(top * 2)
    if not data:
        print("涨停数据不可用（新浪API暂时不可达）")
        return
    limitups = [s for s in data if float(s.get("changepercent", 0)) >= 9.5]
    if not limitups:
        print("今日无涨停")
        return
    print(f"涨停板（涨幅 >= 9.5%）— 共 {len(limitups)} 只")
    print(f"{'代码':<10}{'名称':<10}{'最新':<10}{'涨幅':<10}{'成交额':<14}{'换手':<8}")
    print("-" * 62)
    for s in limitups[:top]:
        code = s.get("code", "")
        name = s.get("name", "")
        price = s.get("trade", "--")
        chg = pct(s.get("changepercent"))
        amt = fmt(s.get("amount"))
        turn = f"{s.get('turnratio', '--')}%"
        print(f"{code:<10}{name:<10}{price:<10}{chg:<10}{amt:<14}{turn:<8}")


def cmd_lianban(top):
    data = fetch_top_gainers(top * 3)
    if not data:
        print("连板数据不可用")
        return
    cands = [(s, float(s.get("changepercent", 0))) for s in data
             if float(s.get("changepercent", 0)) >= 9.5]
    if not cands:
        print("今日无涨停")
        return
    cands.sort(key=lambda x: x[1], reverse=True)
    print("涨幅排行（连板信息需要龙虎榜数据补充）")
    print(f"{'代码':<10}{'名称':<10}{'最新':<10}{'涨幅':<10}{'成交额':<14}")
    print("-" * 54)
    for s, _ in cands[:top]:
        code = s.get("code", "")
        name = s.get("name", "")
        price = s.get("trade", "--")
        chg = pct(s.get("changepercent"))
        amt = fmt(s.get("amount"))
        print(f"{code:<10}{name:<10}{price:<10}{chg:<10}{amt:<14}")


# ─────────────────────────── CLI ───────────────────────────


def main():
    import argparse
    parser = argparse.ArgumentParser(description="xueqiu A股数据获取")
    sub = parser.add_subparsers(dest="cmd")

    p = sub.add_parser("stock", help="个股行情")
    p.add_argument("code")

    p = sub.add_parser("stocks", help="批量行情")
    p.add_argument("codes", nargs="+")

    p = sub.add_parser("longhu", help="龙虎榜")
    p.add_argument("--date", default=None)

    p = sub.add_parser("sector", help="行业板块涨幅")
    p.add_argument("--top", type=int, default=20)

    p = sub.add_parser("sector-flow", help="行业板块资金流（暂不可用）")
    p.add_argument("--top", type=int, default=20)

    p = sub.add_parser("limitup", help="涨停板")
    p.add_argument("--top", type=int, default=50)

    p = sub.add_parser("lianban", help="连板")
    p.add_argument("--top", type=int, default=100)

    args = parser.parse_args()

    fn = {
        "stock": lambda: cmd_stock(args.code),
        "stocks": lambda: cmd_stocks(args.codes if isinstance(args.codes, str) else ",".join(args.codes)),
        "longhu": lambda: cmd_longhu(args.date),
        "sector": lambda: cmd_sector(args.top),
        "sector-flow": lambda: cmd_sector_flow(args.top),
        "limitup": lambda: cmd_limitup(args.top),
        "lianban": lambda: cmd_lianban(args.top),
    }.get(args.cmd)
    if fn:
        fn()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
