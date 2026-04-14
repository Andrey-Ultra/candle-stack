from decimal import Decimal

import runer
import adapter
import algorithm
import reacter

if __name__ == '__main__':

    prof = Decimal("-100")
    a = []
    data_adapters = [
        adapter.YearDatabaseAdapter("SBER", i) for i in range(2025, 2026)
    ]
    ac = reacter.AccepterReacter(start_capital=1_000_000, coefficient=Decimal("0.0004"))

    ind = 0

    for rsi_period in range(10, 25, 2):
        for msl in range(80, 85, 5):
            for mbl in range(20, 40, 5):
                for period in range(350, 400, 50):

                    pr = 0

                    for adp in data_adapters:

                        adp.reset_index()
                        ac.reset()

                        rsi = algorithm.RsiAlgorithm(
                            period=rsi_period,
                            min_sell_level=Decimal(str(msl)),
                            max_buy_level=Decimal(str(mbl)),
                        )

                        trend = algorithm.TrendBuySignal(period=period)

                        composite = algorithm.CompositeAlgorithm(trend, rsi)

                        run = runer.Runer(adapter=adp, algorithm=composite, reacter=ac, view=False)

                        run.run()

                        aa, pr_now = ac.status()

                        pr += pr_now



                    if pr > prof:
                        prof = pr
                        a = [rsi_period, msl, mbl, period]

                    print(ind)
                    ind += 1

                    if ind % 50 == 0:
                        import gc
                        gc.collect()



    print("------")
    print(prof, a)

    '''------
67.696072712400 [20, 80, 20, 350]'''