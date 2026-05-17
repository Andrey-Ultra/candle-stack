from abc import ABC, abstractmethod

from data import candle


class StockAdapter(ABC):

    @abstractmethod
    def get(self) -> candle.Candle | None:
        pass