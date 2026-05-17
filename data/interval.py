from enum import Enum

from t_tech.invest import CandleInterval


class Interval(Enum):
    MIN_5 = 5
    MIN_15 = 15
    HOUR_1 = 60
    DAY_1 = 1440

    def to_tinkoff(self) -> CandleInterval:
        return {
            Interval.MIN_5: CandleInterval.CANDLE_INTERVAL_5_MIN,
            Interval.MIN_15: CandleInterval.CANDLE_INTERVAL_15_MIN,
            Interval.HOUR_1: CandleInterval.CANDLE_INTERVAL_HOUR,
            Interval.DAY_1: CandleInterval.CANDLE_INTERVAL_DAY,
        }[self]
