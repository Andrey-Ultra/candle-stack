import pandas as pd
from lightweight_charts import Chart

from data.candle import Candle


class TradeView:
    def __init__(self):
        self.__chart = Chart()
        self.__chart.show(block=False)
        self.__was_init = False

    def add(self, candle: Candle):
        if not self.__was_init:
            self.__chart.set(pd.DataFrame([candle.to_dict()]))
            self.__was_init = True
            return

        self.__chart.update(pd.Series(candle.to_dict()))

    def buy(self, candle: Candle):
        self.__chart.marker(
            text='BUY',
            position='below',
            shape='arrow_up',
            color='#3880b8',
            time=candle.time
        )

    def sell(self, candle: Candle):
        self.__chart.marker(
            text='SELL',
            position='above',
            shape='arrow_down',
            color='#3880b8',
            time=candle.time
        )
