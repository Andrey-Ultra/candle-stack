from datetime import datetime, timedelta
from t_tech.invest import Client, CandleInterval, HistoricCandle
from config import TOKEN

def q_to_float(quotation):
    if not quotation:
        return 0.0
    return quotation.units + quotation.nano / 1e9

class Candle:
    def __init__(self, candle: HistoricCandle):
        self.time = candle.time
        self.open = q_to_float(candle.open)
        self.high = q_to_float(candle.high)
        self.low = q_to_float(candle.low)
        self.close = q_to_float(candle.close)
        self.volume = candle.volume

    def __str__(self):
        return f"{self.time} {self.open} {self.high} {self.low} {self.close} {self.volume}"

def get_candles_15m(figi: str, from_dt: datetime):
    with Client(TOKEN) as client:
        response = client.market_data.get_candles(
            figi=figi, from_=from_dt, to=from_dt + timedelta(days=1),
            interval=CandleInterval.CANDLE_INTERVAL_15_MIN
        )
        return [Candle(c) for c in response.candles if c.is_complete]

def get_candles_1h(figi: str, from_dt: datetime):
    with Client(TOKEN) as client:
        response = client.market_data.get_candles(
            figi=figi, from_=from_dt, to=from_dt + timedelta(days=4),
            interval=CandleInterval.CANDLE_INTERVAL_HOUR
        )
        return [Candle(c) for c in response.candles if c.is_complete]

def get_candles_1d(figi: str, from_dt: datetime):
    with Client(TOKEN) as client:
        response = client.market_data.get_candles(
            figi=figi, from_=from_dt, to=from_dt + timedelta(days=100),
            interval=CandleInterval.CANDLE_INTERVAL_DAY
        )
        return [Candle(c) for c in response.candles if c.is_complete]

def get_info(ticker: str):
    with Client(TOKEN) as client:
        shares = client.instruments.shares().instruments
        for share in shares:
            if share.ticker == ticker:
                return share
    return None