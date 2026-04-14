import config as cf
import adapter as ad
import algorithm as alg
import reacter as react
import trade_view as tv


class Runer:
    def __init__(self, adapter: ad.StockAdapter, algorithm: alg.TradeAlgorithm, reacter: react.StockReacter,
                 view=False):
        self.__adapter = adapter
        self.__algorithm = algorithm
        self.__reacter = reacter
        self.__in_deal = False
        self.__view = None

        if view:
            self.__view = tv.TradeView()

    def run(self):
        while True:
            new_candle = self.__adapter.get()

            if new_candle is None:
                break


            algo_res = self.__algorithm.add(new_candle)

            if self.__view:
                self.__view.add(new_candle)

            if algo_res and self.__in_deal:
                sell_res = self.__reacter.try_to_sell(new_candle.close)  # НЕ очень реалистично!!
                if sell_res:
                    self.__in_deal = False
                    self.__algorithm.set_status(self.__in_deal)
                    if self.__view:
                        self.__view.sell(new_candle)

            elif algo_res and not self.__in_deal:
                buy_res = self.__reacter.try_to_buy(new_candle.close)
                if buy_res:
                    self.__in_deal = True
                    self.__algorithm.set_status(self.__in_deal)
                    if self.__view:
                        self.__view.buy(new_candle)

        cf.logger.info("There aren't new candles!")
