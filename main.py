from decimal import Decimal

import runer
import adapter
import algorithm
import reacter

if __name__ == '__main__':
    ya_data_adapter = adapter.DatabaseAdapter("SBER")
    bolling = algorithm.BollingerBands(
        period=30,
        trend_period=200,
        std_size=Decimal("2.0"),
        min_width=Decimal("0.003"),
        max_width=Decimal("0.04")
    )
    ac = reacter.AccepterReacter(start_capital=1_000_000, coefficient=Decimal("0.0004"))
    run = runer.Runer(adapter = ya_data_adapter, algorithm = bolling, reacter = ac, view=True)

    run.run()

    ac.print_status()

    input()
