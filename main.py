from decimal import Decimal

import runer
from adapter import db_adapter
from reacter import accepter
from algorithms.rsi_algorithm import RsiAlgorithm
from algorithms.trend_signal import TrendSignal
from algorithms.composite_algorithm import CompositeAlgorithm

if __name__ == '__main__':
    ya_data_adapter = db_adapter.YearDatabaseAdapter(instrument_id=1, year=2026)
    rsi = RsiAlgorithm(period=20, buy_level=20, sell_level=80)
    trend = TrendSignal(period=600)

    comp = CompositeAlgorithm()

    comp.add_algorithm(rsi, 0.75)
    comp.add_algorithm(trend, 0.25)

    ac = accepter.AccepterReacter(start_capital=1_000_000, coefficient=Decimal("0.0004"))
    run = runer.Runer(adapter = ya_data_adapter, algorithm = comp, reacter = ac)

    run.run()

    ac.print_status()

    input()
