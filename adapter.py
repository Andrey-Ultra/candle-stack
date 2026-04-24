from abc import ABC, abstractmethod
from data import candle
import share


class StockAdapter(ABC):

    @abstractmethod
    def get(self) -> candle.Candle | None:
        pass


class DatabaseAdapter(StockAdapter):
    def __init__(self, ticker):
        self.__ticker = ticker
        self.__share = share.Share(ticker)
        self.__cached_candles = self.__share.get_candles()
        self.__index = -1

    def get(self) -> candle.Candle | None:
        self.__index += 1

        if self.__index >= len(self.__cached_candles):
            return None

        return self.__cached_candles[self.__index]


class YearDatabaseAdapter(StockAdapter):
    def __init__(self, ticker, year: int):
        self.__ticker = ticker
        self.__year = year
        self.__share = share.Share(ticker, update=False)
        self.__cached_candles = self.__share.get_candles_by_year(year)
        self.__index = -1

    def get(self) -> candle.Candle | None:
        self.__index += 1

        if self.__index >= len(self.__cached_candles):
            return None

        return self.__cached_candles[self.__index]

    def reset_index(self):
        self.__index = 0
