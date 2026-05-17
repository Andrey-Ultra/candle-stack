from pathlib import Path
from . import candle
from peewee import *
from .interval import Interval
from .instrument_type import InstrumentType

db = SqliteDatabase(
    Path(__file__).parent / "app.db",
    pragmas={'foreign_keys': 1}
)

class BaseModel(Model):
    class Meta:
        database = db


class Instrument(BaseModel):
    name = CharField(unique=True, index=True)
    figi = CharField()
    type = CharField()
    interval = CharField()

    def get_interval(self) -> Interval | None:
        if self.interval is None:
            return None
        return Interval[self.interval]

    def get_type(self) -> InstrumentType | None:
        if self.type is None:
            return None
        return InstrumentType(self.type)

    @classmethod
    def add_instrument(
            cls,
            name: str,
            figi: str,
            instrument_type: InstrumentType = InstrumentType.SHARE,
            interval: Interval = Interval.MIN_5,
    ):
        return cls.create(
            name=name,
            figi=figi,
            type=instrument_type.value,
            interval=interval.name,
        )

    @classmethod
    def delete_instrument(cls, instrument_id: int) -> bool:
        """Удаляет инструмент и все его свечи (CASCADE). Возвращает True если удалён."""
        deleted = cls.delete().where(cls.id == instrument_id).execute()
        return deleted > 0

    @classmethod
    def delete_all(cls) -> int:
        """Удаляет все инструменты и их свечи (CASCADE). Возвращает кол-во удалённых."""
        return cls.delete().execute()

    @classmethod
    def get_all_instruments(cls):
        return list(cls.select())

class CandleDB(BaseModel):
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
    def get_candles(cls, instrument_id: int, start: int = 0, count: int = None):
        query = cls.select().where(cls.instrument == instrument_id).order_by(cls.time).offset(start)
        if count is not None:
            query = query.limit(count)

        return [
            candle.Candle(
                time=row.time,
                open=row.open,
                high=row.high,
                low=row.low,
                close=row.close,
                volume=row.volume,
            )
            for row in query
        ]

    @classmethod
    def get_candles_by_month(cls, instrument_id: int, year: int, month: int, start: int = 0, count: int = None):
        from datetime import datetime
        import calendar
        last_day = calendar.monthrange(year, month)[1]
        from_dt = datetime(year, month, 1)
        to_dt = datetime(year, month, last_day, 23, 59, 59)
        query = (cls.select()
                 .where(cls.instrument == instrument_id)
                 .where(cls.time >= from_dt)
                 .where(cls.time <= to_dt)
                 .order_by(cls.time)
                 .offset(start))
        if count is not None:
            query = query.limit(count)

        return [
            candle.Candle(
                time=row.time,
                open=row.open,
                high=row.high,
                low=row.low,
                close=row.close,
                volume=row.volume,
            )
            for row in query
        ]

    @classmethod
    def get_candles_by_year(cls, instrument_id: int, year: int, start: int = 0, count: int = None):
        from datetime import datetime
        from_dt = datetime(year, 1, 1)
        to_dt = datetime(year + 1, 1, 1)
        query = (cls.select()
                 .where(cls.instrument == instrument_id)
                 .where(cls.time >= from_dt)
                 .where(cls.time < to_dt)
                 .order_by(cls.time)
                 .offset(start))
        if count is not None:
            query = query.limit(count)

        return [
            candle.Candle(
                time=row.time,
                open=row.open,
                high=row.high,
                low=row.low,
                close=row.close,
                volume=row.volume,
            )
            for row in query
        ]

    @classmethod
    def get_first_candle(cls, instrument_id: int) -> candle.Candle | None:
        row = (
            cls.select()
            .where(cls.instrument == instrument_id)
            .order_by(cls.time)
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
    db.create_tables([Instrument, CandleDB], safe=True)

