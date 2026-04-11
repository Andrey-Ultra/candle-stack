from abc import ABC, abstractmethod
import candle
from decimal import Decimal


def sma(candles: list[candle.Candle], period: int) -> Decimal:
    if period <= 0:
        raise ValueError("period must be > 0")
    if len(candles) < period:
        raise ValueError("not enough candles")

    closes_sum = sum((c.close for c in candles[-period:]), Decimal("0"))
    return closes_sum / Decimal(period)


def stddev(candles: list[candle.Candle], period: int) -> Decimal:
    if period <= 0:
        raise ValueError("period must be > 0")
    if len(candles) < period:
        raise ValueError("not enough candles")

    closes = [c.close for c in candles[-period:]]
    mean = sum(closes, Decimal("0")) / Decimal(period)

    variance = sum(((price - mean) ** 2 for price in closes), Decimal("0")) / Decimal(period)
    return variance.sqrt()


class TradeAlgorithm(ABC):
    @abstractmethod
    def set_status(self, status):
        pass

    @abstractmethod
    def add(self, new_candle: candle.Candle) -> bool:
        pass


class BollingerBands(TradeAlgorithm):
    def __init__(self, period: int, trend_period: int, std_size: Decimal, min_width: Decimal, max_width: Decimal):
        if period > trend_period:
            raise ValueError(f"bad value: {period} > {trend_period}")

        self.__period = period
        self.__trend_period = trend_period
        self.__std_size = std_size
        self.__in_deal = False
        self.__buffer = []
        self.__max_width = max_width
        self.__min_width = min_width

    def set_status(self, in_deal: bool):
        self.__in_deal = in_deal

    def add(self, new_candle: candle.Candle):
        if len(self.__buffer) == self.__trend_period:
            self.__buffer.pop(0)

        self.__buffer.append(new_candle)

        if len(self.__buffer) != self.__trend_period:
            return False

        sma_ = sma(self.__buffer, self.__period)
        sma_trend_ = sma(self.__buffer, self.__trend_period)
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

        if sma_trend_ > last_close_:
            return False

        # BUY
        if not self.__in_deal:
            if lower_band > last_close_:
                return True

        return False


class BollingerBandsNoBadDeals(TradeAlgorithm):
    def __init__(self, period: int, trend_period: int, std_size: Decimal, min_width: Decimal, max_width: Decimal):
        if period > trend_period:
            raise ValueError(f"bad value: {period} > {trend_period}")

        self.__period = period
        self.__trend_period = trend_period
        self.__std_size = std_size
        self.__in_deal = False
        self.__buffer = []
        self.__max_width = max_width
        self.__min_width = min_width
        self.__last_buy_price = 0

    def set_status(self, in_deal: bool):
        self.__in_deal = in_deal

    def add(self, new_candle: candle.Candle):
        if len(self.__buffer) == self.__trend_period:
            self.__buffer.pop(0)

        self.__buffer.append(new_candle)

        if len(self.__buffer) != self.__trend_period:
            return False

        sma_ = sma(self.__buffer, self.__period)
        sma_trend_ = sma(self.__buffer, self.__trend_period)
        std_ = stddev(self.__buffer, self.__period)
        last_close_ = self.__buffer[-1].close

        upper_band = sma_ + std_ * self.__std_size
        lower_band = sma_ - std_ * self.__std_size
        width = (upper_band - lower_band) / sma_

        # SELL
        if self.__in_deal:
            if upper_band < last_close_ and last_close_ > self.__last_buy_price:
                return True

        # before BUY

        if width < self.__min_width or width > self.__max_width:
            return False

        if sma_trend_ > last_close_:
            return False

        # BUY
        if not self.__in_deal:
            if lower_band > last_close_:
                self.__last_buy_price = last_close_
                return True

        return False
