from decimal import Decimal

import runer
import adapter
import algorithm
import reacter

if __name__ == '__main__':
    ya_data_adapter = adapter.YearDatabaseAdapter("SBER", 2025)
    rsi = algorithm.RsiAlgorithm(period=20, min_sell_level=Decimal("80"), max_buy_level=Decimal("20"))
    trend = algorithm.TrendBuySignal(period=600)

    all = algorithm.CompositeAlgorithm(trend, rsi)

    ac = reacter.AccepterReacter(start_capital=1_000_000, coefficient=Decimal("0.0004"))
    run = runer.Runer(adapter = ya_data_adapter, algorithm = all, reacter = ac, view=True)

    run.run()

    ac.print_status()

    input()
