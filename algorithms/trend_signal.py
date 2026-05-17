import math
from collections import deque

from .algo import algo_sma
from .stock import StockAlgorithm

from .trade_status import TradeStatus
from .algorithm_result import AlgorithmResult
from data import candle

class TrendSignal(StockAlgorithm):
    def set_status(self, status: TradeStatus):
        pass

    def __init__(self, period: int, sensitivity: float = 1.0):
        self.__period = period
        self.__buffer = deque(maxlen=period)
        self.__sensitivity = sensitivity  # Чувствительность сигнала


    def add(self, new_candle: candle.Candle) -> AlgorithmResult | None:
        self.__buffer.append(new_candle)

        if len(self.__buffer) < self.__period:
            return None

        sma_val = algo_sma(self.__buffer)
        close = float(new_candle.close)

        diff = (close - sma_val) / sma_val
        strength = math.tanh(abs(diff) * self.__sensitivity * 100)

        to_buy = 0.0
        to_sell = 0.0

        if diff > 0:
            to_buy = strength
        elif diff < 0:
            to_sell = strength

        return AlgorithmResult(to_buy=to_buy, to_sell=to_sell)

