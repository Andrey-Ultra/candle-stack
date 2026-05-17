from collections import deque

from .stock import StockAlgorithm

from .trade_status import TradeStatus
from .algorithm_result import AlgorithmResult
from data import candle


class BollingerBands(StockAlgorithm):
    def set_status(self, status: TradeStatus):
        pass

    def __init__(self, period: int, std_size: float, min_width: float, max_width: float, sensitivity: float = 1.0):
        self.__period = period
        self.__std_size = std_size
        self.__buffer = deque(maxlen=period)
        self.__max_width = max_width
        self.__min_width = min_width
        self.__sensitivity = sensitivity


    def add(self, new_candle: candle.Candle) -> AlgorithmResult | None:

        self.__buffer.append(new_candle)

        if len(self.__buffer) != self.__period:
            return None

        sma_val = algo_sma(self.__buffer)
        std_val = algo_stddev(self.__buffer)
        close = float(new_candle.close)

        upper_band = sma_val + std_val * self.__std_size
        lower_band = sma_val - std_val * self.__std_size

        width = (upper_band - lower_band) / sma_val

        if width < self.__min_width or width > self.__max_width:
            return AlgorithmResult(to_buy=0.0, to_sell=0.0)

        to_buy = 0.0
        to_sell = 0.0

        # Покупаем, когда цена ниже нижней линии
        if close < lower_band:
            diff = (lower_band - close) / lower_band
            to_buy = math.tanh(diff * self.__sensitivity * 100)

        # Продаем, когда цена выше верхней линии
        elif close > upper_band:
            diff = (close - upper_band) / upper_band
            to_sell = math.tanh(diff * self.__sensitivity * 100)

        return AlgorithmResult(to_buy=to_buy, to_sell=to_sell)
