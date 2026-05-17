from collections import deque
from . import stock
from data import candle, data_sql

CHUNK_SIZE = 10000


class DatabaseAdapter(stock.StockAdapter):
    def __init__(self, instrument_id: int):
        self.__id = instrument_id
        self.__offset = 0
        self.__buffer = deque()

    def get(self) -> candle.Candle | None:
        # Если буфер пуст, идём в БД за новой партией
        if not self.__buffer:
            new_candles = data_sql.CandleDB.get_candles(
                self.__id,
                start=self.__offset,
                count=CHUNK_SIZE
            )

            # Если база ничего не вернула, значит данные закончились
            if not new_candles:
                return None

            self.__buffer.extend(new_candles)
            self.__offset += len(new_candles)

        # Выдаем первую свечу из буфера за O(1)
        return self.__buffer.popleft()


class MonthDatabaseAdapter(stock.StockAdapter):
    def __init__(self, instrument_id: int, year: int, month: int):
        self.__id = instrument_id
        self.__year = year
        self.__month = month
        self.__offset = 0
        self.__buffer = deque()

    def get(self) -> candle.Candle | None:
        if not self.__buffer:
            new_candles = data_sql.CandleDB.get_candles_by_month(
                self.__id,
                self.__year,
                self.__month,
                start=self.__offset,
                count=CHUNK_SIZE
            )

            if not new_candles:
                return None

            self.__buffer.extend(new_candles)
            self.__offset += len(new_candles)

        return self.__buffer.popleft()


class YearDatabaseAdapter(stock.StockAdapter):
    def __init__(self, instrument_id: int, year: int):
        self.__id = instrument_id
        self.__year = year
        self.__offset = 0
        self.__buffer = deque()

    def get(self) -> candle.Candle | None:
        if not self.__buffer:
            new_candles = data_sql.CandleDB.get_candles_by_year(
                self.__id,
                self.__year,
                start=self.__offset,
                count=CHUNK_SIZE
            )

            if not new_candles:
                return None

            self.__buffer.extend(new_candles)
            self.__offset += len(new_candles)

        return self.__buffer.popleft()