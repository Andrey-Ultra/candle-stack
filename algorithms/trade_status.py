from decimal import Decimal


class TradeStatus:
    def __init__(self, in_deal: bool, price: Decimal):
        self.in_deal = in_deal # True, if it wants to sell
        self.price = price # The price, it was bought