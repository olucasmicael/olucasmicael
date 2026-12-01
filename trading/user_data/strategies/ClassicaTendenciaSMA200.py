"""Clássica 1: seguir tendência com média móvel de 200 dias.

Regra de livro (sem otimização): comprado quando o fechamento diário está acima da
SMA200; vende quando fecha abaixo. Base do "time-series momentum" / trend following.
"""
from pandas import DataFrame
import talib.abstract as ta
from freqtrade.strategy import IStrategy


class ClassicaTendenciaSMA200(IStrategy):
    INTERFACE_VERSION = 3
    timeframe = "1d"
    can_short = False
    startup_candle_count = 200
    minimal_roi = {"0": 100}      # sem alvo de lucro: a saída é a regra
    stoploss = -0.30              # stop de catástrofe, não faz parte da regra
    use_exit_signal = True

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        df["sma200"] = ta.SMA(df, timeperiod=200)
        return df

    def populate_entry_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[(df["close"] > df["sma200"]) & (df["volume"] > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[df["close"] < df["sma200"], "exit_long"] = 1
        return df
