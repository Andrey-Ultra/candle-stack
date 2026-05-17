import math
from collections import deque
import statistics


def algo_sma(candles: deque) -> float:
    prices = [float(c.close) for c in candles]
    return statistics.mean(prices)


def algo_stddev(candles: deque) -> float:
    prices = [float(c.close) for c in candles]
    return statistics.stdev(prices)