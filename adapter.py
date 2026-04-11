from abc import ABC, abstractmethod
import candle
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