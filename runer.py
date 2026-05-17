from adapter.stock import StockAdapter
from algorithms.stock import StockAlgorithm
from algorithms.trade_status import TradeStatus
from reacter.stock import StockReacter


class Runer:
    def __init__(self, adapter: StockAdapter, algorithm: StockAlgorithm, reacter: StockReacter):
        self.__adapter = adapter
        self.__algorithm = algorithm
        self.__reacter = reacter
        self.__in_deal = False
        self.__view = None



    def run(self):
        while True:
            new_candle = self.__adapter.get()

            if new_candle is None:
                break


            algo_res = self.__algorithm.add(new_candle)

            if self.__view:
                self.__view.add(new_candle)

            if not algo_res:
                continue

            if algo_res.to_sell == 1.0 and self.__in_deal:
                sell_res = self.__reacter.try_to_sell(new_candle.close)  # НЕ очень реалистично!!
                if sell_res:
                    self.__in_deal = False
                    self.__algorithm.set_status(TradeStatus(self.__in_deal, price=new_candle.close))
                    if self.__view:
                        self.__view.sell(new_candle)

            elif algo_res.to_buy and not self.__in_deal:
                buy_res = self.__reacter.try_to_buy(new_candle.close)
                if buy_res:
                    self.__in_deal = True
                    self.__algorithm.set_status(TradeStatus(self.__in_deal, new_candle.close))
                    if self.__view:
                        self.__view.buy(new_candle)