"""Clássica 3: reversão de curto prazo RSI(2) de Larry Connors.

Só compra em tendência de alta (fechamento > SMA200) quando o RSI de 2 dias cai
abaixo de 10; sai quando o fechamento passa da SMA de 5 dias. Parâmetros de livro.
"""
from pandas import DataFrame
import talib.abstract as ta
from freqtrade.strategy import IStrategy


class ClassicaRSI2(IStrategy):
    INTERFACE_VERSION = 3
    timeframe = "1d"
    can_short = False
    startup_candle_count = 200
    minimal_roi = {"0": 100}
    stoploss = -0.30
    use_exit_signal = True

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        df["sma200"] = ta.SMA(df, timeperiod=200)
        df["sma5"] = ta.SMA(df, timeperiod=5)
        df["rsi2"] = ta.RSI(df, timeperiod=2)
        return df

    def populate_entry_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[(df["close"] > df["sma200"]) & (df["rsi2"] < 10) & (df["volume"] > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[df["close"] > df["sma5"], "exit_long"] = 1
        return df
