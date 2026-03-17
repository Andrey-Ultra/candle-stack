import sys
import time
from datetime import datetime, timezone, timedelta
from t_tech.invest import Client, CandleInterval, HistoricCandle
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Numeric, BIGINT, UniqueConstraint, \
    func
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.dialects.postgresql import insert
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S',
    stream=sys.stdout
)

# logging.info("Подключаемся к базе данных...")
# logging.warning("FIGI уже существует в базе, пропускаем.")
# logging.error("Не удалось получить свечи для SBER")

TOKEN = "t.YV3h015od611yML7huD5njAEkuutObOZafdVUYvb-u11Sk3SbRRHryHdw6dS_0kQOo4nwYDz1lNoIrjxNHfZzg"
SBER_FIGI = "BBG004730N88"

engine = create_engine('postgresql://postgres:admin@localhost:5432/my_invest_db')
Base = declarative_base()
Session = sessionmaker(bind=engine)


class Instrument(Base):
    __tablename__ = 'instruments'

    id = Column(Integer, primary_key=True)
    ticker = Column(String)
    figi = Column(String, unique=True)
    name = Column(String)
    type = Column(String)
    tracked_from = Column(DateTime)


class Candle15m(Base):
    __tablename__ = 'candles_15m'

    # 1. Основные поля
    id = Column(Integer, primary_key=True)
    # Связь с таблицей инструментов (удалим инструмент — удалятся и его свечи)
    instrument_id = Column(Integer, ForeignKey('instruments.id', ondelete='CASCADE'), nullable=False)

    # 2. Данные свечи
    time = Column(DateTime, nullable=False)
    open = Column(Numeric(18, 4))
    high = Column(Numeric(18, 4))
    low = Column(Numeric(18, 4))
    close = Column(Numeric(18, 4))
    volume = Column(BIGINT)  # Используем BigInteger, так как объемы торгов бывают огромными

    # 3. ЗАЩИТА ОТ ДУБЛИКАТОВ
    # Эта строчка говорит базе: "Не смей записывать две свечи на одно и то же время для одного ID"
    __table_args__ = (
        UniqueConstraint('instrument_id', 'time', name='unique_candle_15m'),
    )


def save_candles_to_db(instrument_id: int, candles: list, table_class):
    if not candles:
        return

    data = [
        {
            "instrument_id": instrument_id,
            "time": c.time,
            "open": c.open,
            "high": c.high,
            "low": c.low,
            "close": c.close,
            "volume": c.volume
        } for c in candles
    ]

    # 2. Создаем специальный INSERT запрос для PostgreSQL
    stmt = insert(table_class).values(data)

    # 3. Добавляем магию: "если конфликт по этим полям — ничего не делать"
    on_conflict_stmt = stmt.on_conflict_do_nothing(
        index_elements=['instrument_id', 'time']
    )

    try:
        with engine.begin() as conn:
            conn.execute(on_conflict_stmt)
        logging.info(f"Обработано {len(data)} свечей для ID {instrument_id}")
    except Exception as e:
        logging.error(f"Ошибка при сохранении свечей: {e}")

def add_instrument(ticker: str, figi: str, name: str, inst_type: str, tracked_from: datetime):
    with Session() as session:
        new_paper = Instrument(
            ticker=ticker,
            figi=figi,
            name=name,
            type=inst_type,
            tracked_from=tracked_from
        )

        session.add(new_paper)
        session.commit()
        logging.info(f"Успешно добавлен instrument: {name}")


def get_all_instruments():
    with Session() as session:
        instruments = session.query(Instrument).all()
        return instruments


def get_all_instrument_ids():
    with Session() as session:
        result = session.query(Instrument.id).all()
        return [i[0] for i in result]

def get_figi_by_id(instr_id: int):
    with Session() as session:
        figi = session.query(Instrument.figi).filter(Instrument.id == instr_id).scalar()
        return figi

def get_ticker_by_id(instr_id: int):
    with Session() as session:
        ticker = session.query(Instrument.ticker).filter(Instrument.id == instr_id).scalar()
        return ticker

def get_start_date_for_update(instrument_id: int):
    with Session() as session:
        # 1. Сначала идем в таблицу 15-минуток и ищем самую "свежую" дату
        last_candle_time = session.query(func.max(Candle15m.time)).filter(
            Candle15m.instrument_id == instrument_id
        ).scalar()

        # 2. Если свечи нашлись, возвращаем время последней
        if last_candle_time:
            # logging.info(f"Нашли последнюю свечу в базе за: {last_candle_time}")
            return last_candle_time

        # 3. Если в 15-минутках пусто, идем в справочник инструментов за tracked_from
        # logging.info("Свечей в базе нет, берем дату из справочника instruments")
        tracked_from = session.query(Instrument.tracked_from).filter(
            Instrument.id == instrument_id
        ).scalar()

        return tracked_from

def q_to_float(quotation):
    if not quotation:
        return 0.0
    return quotation.units + quotation.nano / 1e9


class Candle:
    def __init__(self, candle: HistoricCandle):
        self.time = candle.time
        self.open = q_to_float(candle.open)
        self.high = q_to_float(candle.high)
        self.low = q_to_float(candle.low)
        self.close = q_to_float(candle.close)
        self.volume = candle.volume

    def __str__(self):
        return f"{self.time} {self.open} {self.high} {self.low} {self.close} {self.volume}"


def get_candles_15m(figi: str, from_dt: datetime):
    with Client(TOKEN) as client:
        response = client.market_data.get_candles(
            figi=figi,
            from_=from_dt,
            to=from_dt + timedelta(days=1),
            interval=CandleInterval.CANDLE_INTERVAL_15_MIN
        )

        ans = []
        for candle in response.candles:
            if not candle.is_complete:
                break
            ans.append(Candle(candle))

        return ans


def get_candles_1h(figi: str, from_dt: datetime):
    with Client(TOKEN) as client:
        response = client.market_data.get_candles(
            figi=figi,
            from_=from_dt,
            to=from_dt + timedelta(days=4),
            interval=CandleInterval.CANDLE_INTERVAL_HOUR
        )

        ans = []
        for candle in response.candles:
            if not candle.is_complete:
                break
            ans.append(Candle(candle))

        return ans


def get_candles_1d(figi: str, from_dt: datetime):
    with Client(TOKEN) as client:
        response = client.market_data.get_candles(
            figi=figi,
            from_=from_dt,
            to=from_dt + timedelta(days=100),
            interval=CandleInterval.CANDLE_INTERVAL_DAY
        )

        ans = []
        for candle in response.candles:
            if not candle.is_complete:
                break
            ans.append(Candle(candle))

        return ans


def update_candles_15m(instrument_id: int, from_dt: datetime):
    cur_date = from_dt
    while cur_date < datetime.now():
        try:
            a = get_candles_15m(get_figi_by_id(instrument_id), cur_date)
            save_candles_to_db(instrument_id, a, Candle15m)
        except Exception as e:
            logging.warning(f"При обновлении 15-минутки для {get_ticker_by_id(instrument_id)} с {cur_date} по {cur_date + timedelta(days=1)} ошибка {e}")
            time.sleep(1)
            continue
        logging.info(f"Обновлены 15-минутки для {get_ticker_by_id(instrument_id)} с {cur_date} по {cur_date + timedelta(days=1)}")
        cur_date = cur_date + timedelta(days=1)

def update_candles_1h(figi: str, from_dt: datetime):
    cur_date = from_dt
    while cur_date < datetime.now():
        try:
            a = get_candles_1h(figi, cur_date)
            # todo
        except Exception as e:
            time.sleep(1)
            continue

        cur_date = cur_date + timedelta(days=4)


def update_candles_1d(figi: str, from_dt: datetime):
    cur_date = from_dt
    while cur_date < datetime.now():
        try:
            a = get_candles_1d(figi, cur_date)
            # todo
        except Exception as e:
            time.sleep(1)
            continue

        cur_date = cur_date + timedelta(days=100)


def find_figi_by_ticker(target_ticker: str):
    with Client(TOKEN) as client:
        # Запрашиваем все доступные акции
        shares = client.instruments.shares().instruments
        for share in shares:
            if share.ticker == target_ticker:
                print(f"Нашел! {share.name}")
                print(f"Ticker: {share.ticker}")
                print(f"FIGI: {share.figi}")
                return share.figi
    print("Не нашел такой тикер")

def update_all_candles():
    all_ids = get_all_instrument_ids()
    for id in all_ids:
        start_datetime = get_start_date_for_update(id) + timedelta(minutes=15)
        logging.info(f"Начато обновление для {get_ticker_by_id(id)} с {start_datetime}")
        update_candles_15m(id, start_datetime)


if __name__ == '__main__':
    update_all_candles()
    # fig = find_figi_by_ticker("ROSN")
    # add_instrument("ROSN", fig, "Роснефть", "share", datetime(2020, 1, 1))
    # print(get_start_date_for_update(5))
    # a = get_all_instruments()

    # for i in a:
    #    print(i.id, i.ticker, i.figi, i.name, i.type, i.tracked_from)

    # add_instrument("SBER", "BBG004730N88", "Сбербанк", "share", datetime(2020, 1, 1))

    # moscow_tz = timezone(timedelta(hours=3))
    # dt_utc = datetime(2026, 3, 1, 0, 0)
    #
    # mas = get_candles_1h(SBER_FIGI, dt_utc)
    # update_candles_15m(4, dt_utc)
    #
    # for i in mas:
    #     print(i)
