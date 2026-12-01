"""Estratégia de exemplo, propositalmente simples e transparente.

Ideia: só compra a favor da tendência de alta (EMA50 > EMA200) quando o preço
dá uma recuada (RSI baixo). Sai quando o RSI fica esticado ou no stop.
Não é recomendação. Serve para aprender o fluxo backtest -> dry-run.
"""
from pandas import DataFrame
import talib.abstract as ta
from freqtrade.strategy import IStrategy, IntParameter


class TendenciaPullback(IStrategy):
    INTERFACE_VERSION = 3
    timeframe = "1h"
    can_short = False
    startup_candle_count = 200

    # Gestão de risco fixa: nada de "o bot decide".
    stoploss = -0.05                # perda máxima de 5% por operação
    trailing_stop = True
    trailing_stop_positive = 0.02
    trailing_stop_positive_offset = 0.04
    trailing_only_offset_is_reached = True
    minimal_roi = {"0": 0.10, "48": 0.04, "120": 0.0}

    rsi_compra = IntParameter(20, 45, default=35, space="buy")
    rsi_venda = IntParameter(60, 85, default=70, space="sell")

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        df["ema50"] = ta.EMA(df, timeperiod=50)
        df["ema200"] = ta.EMA(df, timeperiod=200)
        df["rsi"] = ta.RSI(df, timeperiod=14)
        return df

    def populate_entry_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[
            (df["ema50"] > df["ema200"])
            & (df["close"] > df["ema200"])
            & (df["rsi"] < self.rsi_compra.value)
            & (df["volume"] > 0),
            "enter_long",
        ] = 1
        return df

    def populate_exit_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[(df["rsi"] > self.rsi_venda.value) & (df["volume"] > 0), "exit_long"] = 1
        return df
