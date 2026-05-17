from .stock import StockAlgorithm

from .trade_status import TradeStatus
from .algorithm_result import AlgorithmResult
from data import candle

class CompositeAlgorithm(StockAlgorithm):
    def __init__(self, threshold: float = 0.7):
        self.__algorithms = []
        self.__coef = []
        self.__threshold = threshold  # Порог, выше которого сигнал станет "1"
        self.__status = None

    def set_status(self, status: TradeStatus):
        self.__status = status
        # Прокидываем статус во все вложенные алгоритмы
        for algo in self.__algorithms:
            algo.set_status(status)

    def add_algorithm(self, algorithm: StockAlgorithm, coef: float):
        self.__algorithms.append(algorithm)
        self.__coef.append(coef)

    def add(self, new_candle: candle.Candle) -> AlgorithmResult | None:
        weighted_buy = 0.0
        weighted_sell = 0.0
        total_weight = sum(self.__coef)

        if not total_weight:
            return AlgorithmResult(0.0, 0.0)

        for algo, coef in zip(self.__algorithms, self.__coef):
            res = algo.add(new_candle)

            if res is None:
                # Если хотя бы один индикатор еще не накопил буфер — ждем
                return None

            weighted_buy += res.to_buy * coef
            weighted_sell += res.to_sell * coef

        # Вычисляем средневзвешенную уверенность
        final_buy_prob = weighted_buy / total_weight
        final_sell_prob = weighted_sell / total_weight

        # ПРЕВРАЩАЕМ В 0 ИЛИ 1 (Thresholding)
        # Если уверенность выше порога (например, 0.7), выдаем 1.0, иначе 0.0
        buy_signal = 1.0 if final_buy_prob >= self.__threshold else 0.0
        sell_signal = 1.0 if final_sell_prob >= self.__threshold else 0.0

        return AlgorithmResult(to_buy=buy_signal, to_sell=sell_signal)

