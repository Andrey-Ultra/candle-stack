class AlgorithmResult:
    def __init__(self, to_buy: float, to_sell: float):
        self.to_buy = to_buy # [0; 1] -> 0%; 100%
        self.to_sell = to_sell #[0; 1] -> 0%; 100%