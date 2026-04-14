import datetime
import time
import candle
import database_sql
import tinkoff_api
from time_utils import ensure_moscow, now_moscow
from lightweight_charts import Chart
import pandas as pd


class Share:
    def __init__(self, ticker: str,
                 figi: str = None,
                 name: str = None,
                 update: bool = True
                 ):
        if database_sql.Instrument.get_by_ticker(ticker) is None:
            if figi is None:
                share_info = tinkoff_api.get_info(ticker)
                figi = share_info.figi
                if name is None:
                    name = share_info.name
            database_sql.Instrument.add_ticker(ticker, figi, name, "share")

        instrument = database_sql.Instrument.get_by_ticker(ticker)

        self.__instrument_id = instrument.id
        self.__ticker = ticker
        self.__figi = instrument.figi
        self.__name = instrument.name
        self.__type = instrument.type
        self.__chart = Chart()
        self.__df = None

        if update: self.update(None)

    def update(self, start_time: datetime.datetime = None):
        if start_time is None:
            start = database_sql.Candle.get_last_candle(self.__instrument_id)
            if start is None:
                return
            else:
                start_time = start.time

        current_dt = ensure_moscow(start_time)
        now = now_moscow()

        while current_dt < now:
            try:
                api_candles = tinkoff_api.get_candles_15m(self.__figi, current_dt)

                if api_candles:
                    for cur_candle in api_candles:
                        # print(cur_candle)
                        try:
                            database_sql.Candle.add_candle(self.__instrument_id, cur_candle)
                        except Exception as e:
                            pass
                else:
                    pass

                current_dt += datetime.timedelta(days=1)
                time.sleep(0.2)

            except Exception as e:
                time.sleep(10)
                continue

        data = []
        for c in self.get_candles():
            data.append({
                'time': c.time,
                'open': float(c.open),
                'high': float(c.high),
                'low': float(c.low),
                'close': float(c.close),
                'volume': int(c.volume),
            })

        df = pd.DataFrame(data).sort_values('time').reset_index(drop=True)

        ts = pd.to_datetime(df['time'])
        if getattr(ts.dt, 'tz', None) is not None:
            ts = ts.dt.tz_localize(None)

        df['time'] = ts.astype('datetime64[ns]')

        self.__df = df
        self.__chart.set(df)

    def get_candles(self) -> list[candle.Candle]:
        return database_sql.Candle.get_candles(
            self.__instrument_id)

    def get_candles_by_year(self, year: int) -> list[candle.Candle]:
        return database_sql.Candle.get_candles_by_year(
            self.__instrument_id, year
        )

    def get_df(self):
        return self.__df

    def get_chart(self):
        return self.__chart

    def add_sma(self, period: int = 50):
        line = self.__chart.create_line(f'SMA {period}')
        sma_data = pd.DataFrame({
            'time': self.__df['time'],
            f'SMA {period}': self.__df['close'].rolling(window=period).mean()
        }).dropna()
        line.set(sma_data)
