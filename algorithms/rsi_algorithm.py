import math
from collections import deque
from decimal import Decimal

from .stock import StockAlgorithm

from .trade_status import TradeStatus
from .algorithm_result import AlgorithmResult
from data import candle



class RsiAlgorithm(StockAlgorithm):
    def set_status(self, status: TradeStatus):
        pass

    def __init__(self, period: int, buy_level: float = 30.0, sell_level: float = 70.0, sensitivity: float = 1.0):
        self.__period = period
        self.__buy_level = buy_level  # Обычно 30
        self.__sell_level = sell_level  # Обычно 70
        self.__sensitivity = sensitivity
        # Нам нужно period + 1 свечей, чтобы получить period изменений цены
        self.__buffer = deque(maxlen=period + 1)

    def add(self, new_candle: candle.Candle) -> AlgorithmResult | None:
        self.__buffer.append(new_candle)

        if len(self.__buffer) < self.__period + 1:
            return None

        gain = Decimal("0")
        loss = Decimal("0")

        # 1. Расчет средних приростов и убытков (SMA style как в твоем коде)
        for i in range(1, len(self.__buffer)):
            prev_close = self.__buffer[i - 1].close
            curr_close = self.__buffer[i].close

            diff = curr_close - prev_close
            if diff > 0:
                gain += diff
            else:
                loss += abs(diff)

        avg_gain = float(gain / self.__period)
        avg_loss = float(loss / self.__period)

        # 2. Расчет RSI
        if avg_loss == 0:
            rsi_val = 100.0
        else:
            rs = avg_gain / avg_loss
            rsi_val = 100.0 - (100.0 / (1.0 + rs))

        to_buy = 0.0
        to_sell = 0.0

        # 3. ЛОГИКА ВЕРОЯТНОСТИ (Смещение относительно порогов)

        # Перепроданность (BUY): RSI ниже buy_level (30)
        if rsi_val < self.__buy_level:
            # Насколько глубоко мы зашли в зону (от 0 до 1 относительно порога)
            diff_ratio = (self.__buy_level - rsi_val) / self.__buy_level
            to_buy = math.tanh(diff_ratio * self.__sensitivity * 100)

        # Перекупленность (SELL): RSI выше sell_level (70)
        elif rsi_val > self.__sell_level:
            # Насколько глубоко мы зашли в зону (дистанция до 100)
            diff_ratio = (rsi_val - self.__sell_level) / (100.0 - self.__sell_level)
            to_sell = math.tanh(diff_ratio * self.__sensitivity * 100)

        return AlgorithmResult(to_buy=to_buy, to_sell=to_sell)