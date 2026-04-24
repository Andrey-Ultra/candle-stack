from datetime import datetime, timedelta
from decimal import Decimal

from t_tech.invest import Client, CandleInterval, HistoricCandle
import config
from time_utils import ensure_moscow
from data import candle


def q_to_decimal(quotation) -> Decimal:
    if not quotation:
        return Decimal("0")

    return Decimal(quotation.units) + (Decimal(quotation.nano) / Decimal("1000000000"))


def create_candle(t_candle: HistoricCandle) -> candle.Candle:
    return candle.Candle(ensure_moscow(t_candle.time),
                         q_to_decimal(t_candle.open),
                         q_to_decimal(t_candle.high),
                         q_to_decimal(t_candle.low),
                         q_to_decimal(t_candle.close),
                         t_candle.volume)

def get_candles_15m(figi: str, from_dt: datetime):
    from_dt = ensure_moscow(from_dt)
    with Client(config.TOKEN) as client:
        response = client.market_data.get_candles(
            figi=figi, from_=from_dt, to=from_dt + timedelta(days=1),
            interval=CandleInterval.CANDLE_INTERVAL_15M
        )
        return [create_candle(c) for c in response.candles if c.is_complete]


def get_info(ticker: str):
    with Client(config.TOKEN) as client:
        shares = client.instruments.shares().instruments
        for share in shares:
            if share.ticker == ticker:
                return share
    return None
