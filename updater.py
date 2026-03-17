import time
import logging
from datetime import datetime, timedelta

from database import Candle15m
from crud import (
    get_figi_by_id, get_ticker_by_id, save_candles_to_db,
    get_start_date_for_update, get_all_instrument_ids
)
from api import get_candles_15m, get_candles_1h, get_candles_1d

def update_candles_15m(instrument_id: int, from_dt: datetime):
    cur_date = from_dt
    while cur_date < datetime.now():
        try:
            a = get_candles_15m(get_figi_by_id(instrument_id), cur_date)
            save_candles_to_db(instrument_id, a, Candle15m)
        except Exception as e:
            logging.warning(f"При обновлении 15-минутки для {get_ticker_by_id(instrument_id)} с {cur_date} ошибка {e}")
            time.sleep(1)
            continue
        logging.info(f"Обновлены 15-минутки для {get_ticker_by_id(instrument_id)} с {cur_date}")
        cur_date = cur_date + timedelta(days=1)

# TODO: Дописать update_candles_1h и update_candles_1d аналогичным образом

def update_all_candles():
    all_ids = get_all_instrument_ids()
    for inst_id in all_ids:
        start_datetime = get_start_date_for_update(inst_id) + timedelta(minutes=15)
        logging.info(f"Начато обновление для {get_ticker_by_id(inst_id)} с {start_datetime}")
        update_candles_15m(inst_id, start_datetime)