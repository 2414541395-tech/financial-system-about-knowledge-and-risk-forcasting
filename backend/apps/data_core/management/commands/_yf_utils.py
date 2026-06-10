"""
yfinance 工具函数：通过 Yahoo Finance API 直接拉取数据
绕过 yfinance Ticker 限流问题，使用 cookie session 模拟浏览器请求
"""
import time
import requests
import pandas as pd
from datetime import datetime, timezone


_session = None


def _get_session():
    """获取或创建带 cookie 的 requests session"""
    global _session
    if _session is not None:
        return _session

    _session = requests.Session()
    _session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
    })
    # 获取 Yahoo cookie（避免 429 限流）
    try:
        _session.get('https://fc.yahoo.com/', timeout=15)
    except Exception:
        pass

    return _session


def fetch_chart_data(symbol, start, end, retries=3, delay=10):
    """
    通过 Yahoo Finance chart API 直接拉取 OHLCV 数据
    比 yfinance.Ticker.history() 更稳定，减少不必要的元数据请求
    """
    from datetime import datetime

    # 转换为 Unix 时间戳
    dt_start = datetime.strptime(str(start)[:10], '%Y-%m-%d')
    dt_end = datetime.strptime(str(end)[:10], '%Y-%m-%d')
    period1 = int(dt_start.replace(tzinfo=timezone.utc).timestamp())
    period2 = int(dt_end.replace(tzinfo=timezone.utc).timestamp())

    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&period1={period1}&period2={period2}'

    last_error = None
    for attempt in range(retries):
        try:
            session = _get_session()
            r = session.get(url, timeout=30)

            if r.status_code == 429:
                last_error = RuntimeError(f'{symbol}: 429 限流')
                if attempt < retries - 1:
                    wait = delay * (attempt + 1) * 2
                    print(f'    被限流，等待 {wait} 秒...')
                    time.sleep(wait)
                continue

            if r.status_code != 200:
                last_error = RuntimeError(f'{symbol}: HTTP {r.status_code}')
                continue

            data = r.json()
            result = data['chart']['result'][0]
            timestamps = result['timestamp']
            quotes = result['indicators']['quote'][0]

            rows = []
            for i, ts in enumerate(timestamps):
                rows.append({
                    'Date': datetime.fromtimestamp(ts, tz=timezone.utc),
                    'Open': quotes['open'][i],
                    'High': quotes['high'][i],
                    'Low': quotes['low'][i],
                    'Close': quotes['close'][i],
                    'Volume': quotes['volume'][i] if quotes['volume'][i] else 0,
                })

            df = pd.DataFrame(rows)
            df.set_index('Date', inplace=True)
            return df

        except Exception as e:
            last_error = e
            if attempt < retries - 1:
                wait = delay * (attempt + 1)
                print(f'    重试 {attempt + 2}/{retries}，等待 {wait} 秒...')
                time.sleep(wait)

    raise last_error or RuntimeError(f'无法获取 {symbol} 数据')
