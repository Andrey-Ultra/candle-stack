from abc import ABC, abstractmethod
from decimal import Decimal

class StockReacter(ABC):
    @abstractmethod
    def try_to_sell(self, price: Decimal) -> bool:
        pass

    @abstractmethod
    def try_to_buy(self, price: Decimal) -> bool:
        pass
