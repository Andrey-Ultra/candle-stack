from abc import ABC, abstractmethod
from decimal import Decimal

class StockReacter(ABC):
    @abstractmethod
    def try_to_sell(self, price: Decimal) -> bool:
        pass

    @abstractmethod
    def try_to_buy(self, price: Decimal) -> bool:
        pass


class AccepterReacter(StockReacter):
    def __init__(self, start_capital: int, coefficient: Decimal):
        self.__start_capital = start_capital
        self.__last_complete_capital = self.__start_capital
        self.__coefficient = coefficient
        self.__capital = self.__start_capital
        self.__share_cnt = 0
        self.__sell_cnt = 0
        self.__last_capital = 0
        self.__good_deals = 0

    def reset(self):
        self.__last_complete_capital = self.__start_capital
        self.__capital = self.__start_capital
        self.__share_cnt = 0
        self.__sell_cnt = 0
        self.__last_capital = 0
        self.__good_deals = 0

    def try_to_sell(self, price: Decimal):
        price *= (Decimal("1") - self.__coefficient)
        self.__capital += self.__share_cnt * price
        self.__share_cnt = 0

        if self.__capital >= self.__last_capital:
            self.__good_deals += 1

        self.__last_complete_capital = self.__capital
        self.__sell_cnt += 1
        return True

    def try_to_buy(self, price: Decimal):
        self.__last_capital = self.__capital

        price *= (Decimal("1") + self.__coefficient)
        self.__share_cnt = self.__capital // price
        self.__capital = self.__capital % price
        return True

    def status(self):
        profit = ((self.__last_complete_capital / self.__start_capital) - 1) * 100

        return self.__last_complete_capital, profit

    def print_status(self):
        print(f"the capital: {self.__start_capital} -> {self.__last_complete_capital}")
        print(f"the total sell count is {self.__sell_cnt}, good deals count is {self.__good_deals}")
        profit = ((self.__last_complete_capital / self.__start_capital) - 1) * 100
        print(f"Total profit: {profit:.2f}%")