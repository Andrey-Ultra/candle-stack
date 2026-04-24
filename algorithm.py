from abc import ABC, abstractmethod
from collections import deque

from data import candle
from decimal import Decimal


def sma(candles: deque, period: int) -> Decimal:
    start_index = len(candles) - period
    closes_sum = Decimal("0")
    for i in range(start_index, len(candles)):
        closes_sum += candles[i].close

    return closes_sum / Decimal(period)


def stddev(candles: deque, period: int) -> Decimal:
    start_index = len(candles) - period
    subset_closes = []
    for i in range(start_index, len(candles)):
        subset_closes.append(candles[i].close)

    mean = sum(subset_closes, Decimal("0")) / Decimal(period)
    variance = sum(((price - mean) ** 2 for price in subset_closes), Decimal("0")) / Decimal(period)
    return variance.sqrt()


class TradeAlgorithm(ABC):
    @abstractmethod
    def set_status(self, status):
        pass

    @abstractmethod
    def add(self, new_candle: candle.Candle) -> bool:
        pass


class CompositeAlgorithm(TradeAlgorithm):
    def __init__(self, *algorithms: TradeAlgorithm):
        self.__algorithms = algorithms

    def set_status(self, status):
        for algorithm in self.__algorithms:
            algorithm.set_status(status)

    def add(self, new_candle: candle.Candle) -> bool:
        ans = True
        for algorithm in self.__algorithms:
            res = algorithm.add(new_candle)
            ans = ans and res

        return ans


class TrendSignal(TradeAlgorithm):
    def __init__(self, period: int):
        self.__in_deal = None
        self.__period = period
        self.__buffer = deque(maxlen=period)

    def set_status(self, in_deal: bool):
        self.__in_deal = in_deal

    def add(self, new_candle: candle.Candle) -> bool:
        self.__buffer.append(new_candle)

        if len(self.__buffer) != self.__period:
            return False

        sma_ = sma(self.__buffer, self.__period)

        # SELL
        if self.__in_deal:
            if sma_ > new_candle.close:
                return True

        # BUY
        if not self.__in_deal:
            if sma_ < new_candle.close:
                return True

        return False


class TrendBuySignal(TradeAlgorithm):
    def __init__(self, period: int):
        self.__in_deal = None
        self.__period = period
        self.__buffer = deque(maxlen=period)

    def set_status(self, in_deal: bool):
        self.__in_deal = in_deal

    def add(self, new_candle: candle.Candle) -> bool:
        self.__buffer.append(new_candle)

        if len(self.__buffer) != self.__period:
            return False

        sma_ = sma(self.__buffer, self.__period)

        # SELL
        if self.__in_deal:
            return True

        # BUY
        if not self.__in_deal:
            if sma_ < new_candle.close:
                return True

        return False


class BollingerBands(TradeAlgorithm):
    def __init__(self, period: int, std_size: Decimal, min_width: Decimal, max_width: Decimal):
        self.__period = period
        self.__std_size = std_size
        self.__in_deal = False
        self.__buffer = deque(maxlen=period)
        self.__max_width = max_width
        self.__min_width = min_width

    def set_status(self, in_deal: bool):
        self.__in_deal = in_deal

    def add(self, new_candle: candle.Candle):

        self.__buffer.append(new_candle)

        if len(self.__buffer) != self.__period:
            return False

        sma_ = sma(self.__buffer, self.__period)
        std_ = stddev(self.__buffer, self.__period)
        last_close_ = self.__buffer[-1].close

        upper_band = sma_ + std_ * self.__std_size
        lower_band = sma_ - std_ * self.__std_size
        width = (upper_band - lower_band) / sma_

        # SELL
        if self.__in_deal:
            if upper_band < last_close_:
                return True

        # before BUY
        if width < self.__min_width or width > self.__max_width:
            return False

        # BUY
        if not self.__in_deal:
            if lower_band > last_close_:
                return True

        return False


class RsiAlgorithm(TradeAlgorithm):
    def __init__(self, period: int, min_sell_level: Decimal, max_buy_level: Decimal):
        self.__period = period
        self.__min_sell_level = min_sell_level
        self.__max_buy_level = max_buy_level
        self.__in_deal = False
        self.__buffer = deque(maxlen=period + 1)
        self.__last_up_sell_level = False
        self.__last_under_buy_level = False

    def set_status(self, in_deal):
        self.__in_deal = in_deal
        self.__last_up_sell_level = False
        self.__last_under_buy_level = False

    def add(self, new_candle: candle.Candle) -> bool:
        self.__buffer.append(new_candle)

        if len(self.__buffer) != self.__period + 1:
            return False

        gain = Decimal("0")
        loss = Decimal("0")

        for i in range(1, self.__period + 1):
            if self.__buffer[i - 1].close < self.__buffer[i].close:
                gain += (self.__buffer[i].close - self.__buffer[i - 1].close)
            if self.__buffer[i - 1].close > self.__buffer[i].close:
                loss += (self.__buffer[i - 1].close - self.__buffer[i].close)

        average_gain = gain / self.__period
        average_loss = loss / self.__period

        if average_loss == 0:
            rsi = Decimal("100")
        else:
            rs = average_gain / average_loss
            rsi = Decimal("100") - (Decimal("100") / (Decimal("1") + rs))

        if self.__in_deal:
            if rsi < self.__min_sell_level and self.__last_up_sell_level:
                return True
        else:
            if rsi > self.__max_buy_level and self.__last_under_buy_level:
                return True

        self.__last_up_sell_level = rsi > self.__min_sell_level
        self.__last_under_buy_level = rsi < self.__max_buy_level

        return False