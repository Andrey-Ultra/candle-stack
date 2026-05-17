from enum import Enum


class InstrumentType(Enum):
    SHARE = "share"
    FUTURE = "future"
    BOND = "bond"
    ETF = "etf"
    CURRENCY = "currency"
