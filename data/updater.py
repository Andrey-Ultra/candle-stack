import datetime
import time
from rich.console import Console

from . import data_sql, tinkoff_data_api, time_utils


# Лимиты Tinkoff API на длину окна одного запроса
MAX_RANGE = {
    5: datetime.timedelta(days=1),
    15: datetime.timedelta(days=1),
    60: datetime.timedelta(days=7),
    1440: datetime.timedelta(days=365),
}


def update(instrument_id: int, from_dt: datetime.datetime | None = None, console: Console | None = None):
    instrument = data_sql.Instrument.get_by_id(instrument_id)
    figi = instrument.figi
    interval = instrument.get_interval()
    step = MAX_RANGE[interval.value]

    if from_dt is None:
        last = data_sql.CandleDB.get_last_candle(instrument_id)
        if last is None:
            if console:
                console.print(f"[red]Instrument {instrument_id} haven't start date![/red]")
            return
        from_dt = last.time

    # 1. Приводим старт к Москве ОДИН РАЗ
    start_dt = time_utils.ensure_moscow(from_dt)
    current_dt = start_dt
    now = time_utils.now_moscow()

    total_seconds = max((now - start_dt).total_seconds(), 1)

    from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn, TaskProgressColumn

    with Progress(
            TextColumn("[bold cyan]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TextColumn("•"),
            TimeElapsedColumn(),
            console=console,
    ) as progress:
        task = progress.add_task(instrument.name, total=total_seconds)

        while current_dt < now:
            to_dt = min(current_dt + step, now)
            try:
                candles = tinkoff_data_api.get_candles(figi, current_dt, to_dt, interval)
                for c in candles:
                    try:
                        data_sql.CandleDB.add_candle(instrument_id, c)
                    except Exception:
                        pass

                # 2. Двигаем время
                current_dt = to_dt

                # 3. Считаем прогресс относительно start_dt (оба aware)
                elapsed = (current_dt - start_dt).total_seconds()
                progress.update(task, completed=min(elapsed, total_seconds))

                # Небольшая пауза, чтобы не душить API
                time.sleep(0.1)

            except Exception as e:
                if console:
                    console.print(f"[red]Ошибка API: {e}[/red]")
                time.sleep(5)