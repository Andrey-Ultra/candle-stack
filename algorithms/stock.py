from abc import ABC, abstractmethod
from .trade_status import TradeStatus
from .algorithm_result import AlgorithmResult
from data import candle

class StockAlgorithm(ABC):
    @abstractmethod
    def set_status(self, status: TradeStatus):
        pass

    @abstractmethod
    def add(self, new_candle: candle.Candle) -> AlgorithmResult | None:
        pass