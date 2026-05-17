import datetime
from decimal import Decimal


class Candle:
    def __init__(
            self,
            time: datetime.datetime,
            open: Decimal,
            high: Decimal,
            low: Decimal,
            close: Decimal,
            volume: int,
    ):
        self.time = time
        self.open = open
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume

    def __str__(self):
        return str(self.to_dict())

    __repr__ = __str__

    def to_dict(self):
        return {
            'time': self.time,
            'open': float(self.open),
            'high': float(self.high),
            'low': float(self.low),
            'close': float(self.close),
            'volume': self.volume
        }