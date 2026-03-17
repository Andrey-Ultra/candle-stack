import config
import api
import database as db
import datetime

def add_share(ticker: str, start: datetime.datetime):
    info = api.get_info(ticker)
    if info is None:
        return

    db.Instrument.create(
        ticker=ticker,
        figi=info['figi'],
        name=info['name'],
        type="share",
        tracked_from=start
    )



if __name__ == '__main__':


    # Допустим, мы хотим получить данные по Сбербанку (если у него ID = 1 в твоей базе)
    # с 1 января по 10 января.
    # start_dt = datetime(2023, 1, 1)
    # end_dt = datetime(2023, 12, 31)
    #
    #
    #
    # # 2. Получаем ДНЕВКИ
    # df_days = get_aggregated_candles(instrument_id=6, start_time=start_dt, end_time=end_dt, timeframe='W-MON')
    #
    # for i in df_days.index:
    #     row = df_days.loc[i]
    #     print(i, row["open"] - row["close"])

    # Запуск основного процесса
    # update_all_candles()

    # Закомментированные тестовые вызовы:
    # fig = find_figi_by_ticker("ROSN")
    # add_instrument("ROSN", fig, "Роснефть", "share", datetime(2025, 1, 1))