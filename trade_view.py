import datetime

import pandas as pd
from lightweight_charts import Chart

from data.candle import Candle
import random

def random_color() -> str:
    r = random.randint(100, 255)
    g = random.randint(100, 255)
    b = random.randint(100, 255)
    return f'#{r:02x}{g:02x}{b:02x}'


class TradeView:
    def __init__(self):
        self.__chart = Chart()
        self.__chart.show(block=False)
        self.__was_init = False
        self.__lines = {}

    def get_or_create_line(self, name):
        if name not in self.__lines:
            self.__lines[name] = self.__chart.create_line(name=name, color=random_color())

        return self.__lines[name]

    def add_lines(self, lines: dict[str, tuple[datetime.datetime, float]]):
        for name, point in lines.items():
            line = self.get_or_create_line(name)
            series = pd.Series({'time': point[0], name: point[1]})
            if line.data.empty:
                line.set(pd.DataFrame([{'time': point[0], name: point[1]}]))
            else:
                line.update(series)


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
