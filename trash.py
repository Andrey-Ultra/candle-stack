from datetime import datetime

from data import data_sql, updater
from data.interval import Interval
from data.instrument_type import InstrumentType

FIGI = "BBG004730N88"  # SBER

# data_sql.initialize()
# data_sql.Instrument.add_instrument("Sber 5 min", FIGI, InstrumentType.SHARE, Interval.MIN_5)

updater.update(2, from_dt=datetime(2025, 1, 1))

all_candle = data_sql.CandleDB.get_candles(2)

print(len(all_candle))
print(all_candle[:5])
print(all_candle[-5:])
