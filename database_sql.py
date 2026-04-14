import datetime
import candle
from peewee import *

db = SqliteDatabase("app.db")


class BaseModel(Model):
    class Meta:
        database = db


class Instrument(BaseModel):
    ticker = CharField(unique=True, index=True)
    figi = CharField()
    name = CharField(null=True)
    type = CharField()

    @classmethod
    def get_by_ticker(cls, ticker: str) -> "Instrument | None":
        return cls.get_or_none(cls.ticker == ticker)

    @classmethod
    def add_ticker(
            cls,
            ticker: str,
            figi: str,
            name: str | None,
            instrument_type: str,
    ):
        return cls.create(
            ticker=ticker,
            figi=figi,
            name=name,
            type=instrument_type,
        )


class Candle(BaseModel):
    instrument = ForeignKeyField(
        Instrument,
        backref="candles",
        on_delete="CASCADE",
    )
    time = DateTimeField(index=True)
    open = DecimalField(max_digits=20, decimal_places=10)
    high = DecimalField(max_digits=20, decimal_places=10)
    low = DecimalField(max_digits=20, decimal_places=10)
    close = DecimalField(max_digits=20, decimal_places=10)
    volume = BigIntegerField()

    class Meta:
        indexes = (
            (("instrument", "time"), True),
        )

    @classmethod
    def add_candle(cls, instrument_id: int, candle: candle.Candle):
        return cls.create(
            instrument=instrument_id,
            time=candle.time,
            open=candle.open,
            high=candle.high,
            low=candle.low,
            close=candle.close,
            volume=candle.volume,
        )

    @classmethod
    def get_candles(cls, instrument_id: int) -> list[candle.Candle]:
        rows = cls.select().where(cls.instrument == instrument_id).order_by(cls.time)

        return [
            candle.Candle(
                time=row.time,
                open=row.open,
                high=row.high,
                low=row.low,
                close=row.close,
                volume=row.volume,
            )
            for row in rows
        ]

    @classmethod
    def get_candles_by_year(cls, instrument_id: int, year: int) -> list[candle.Candle]:
        start = datetime.datetime(year, 1, 1)
        end = datetime.datetime(year + 1, 1, 1)
        rows = (
            cls.select()
            .where(
                (cls.instrument == instrument_id)
                & (cls.time >= start)
                & (cls.time < end)
            )
            .order_by(cls.time)
        )

        return [
            candle.Candle(
                time=row.time,
                open=row.open,
                high=row.high,
                low=row.low,
                close=row.close,
                volume=row.volume,
            )
            for row in rows
        ]

    @classmethod
    def get_last_candle(cls, instrument_id: int) -> candle.Candle | None:
        row = (
            cls.select()
            .where(cls.instrument == instrument_id)
            .order_by(cls.time.desc())
            .first()
        )

        if row is None:
            return None

        return candle.Candle(
            time=row.time,
            open=row.open,
            high=row.high,
            low=row.low,
            close=row.close,
            volume=row.volume,
        )


def initialize():
    db.connect(reuse_if_open=True)
    db.create_tables([Instrument, Candle], safe=True)


if __name__ == '__main__':
    initialize()
