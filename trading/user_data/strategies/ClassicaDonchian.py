"""Clássica 2: rompimento de canal Donchian (regra "Tartarugas", sistema 1).

Compra quando fecha acima da máxima dos 20 dias anteriores; sai quando fecha abaixo
da mínima dos 10 dias anteriores. Parâmetros de livro, sem otimização.
"""
from pandas import DataFrame
from freqtrade.strategy import IStrategy


class ClassicaDonchian(IStrategy):
    INTERFACE_VERSION = 3
    timeframe = "1d"
    can_short = False
    startup_candle_count = 30
    minimal_roi = {"0": 100}
    stoploss = -0.30
    use_exit_signal = True

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        # shift(1): só olha dias ANTERIORES, evita usar o futuro (lookahead).
        df["max20"] = df["high"].rolling(20).max().shift(1)
        df["min10"] = df["low"].rolling(10).min().shift(1)
        return df

    def populate_entry_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[(df["close"] > df["max20"]) & (df["volume"] > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[df["close"] < df["min10"], "exit_long"] = 1
        return df
