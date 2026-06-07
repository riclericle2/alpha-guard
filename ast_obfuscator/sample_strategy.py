"""A small sample quant strategy with KNOWN secret parameters (ground truth).

The 'alpha' here is: enter long when RSI(14) < 30 and 5-day momentum > 0,
sizing 50 shares; exit when RSI(14) > 70. The secret numbers (14, 30, 70, 5,
50) and the indicator names are what must NOT leak to the cloud LLM.
"""


def rsi_threshold_entry(prices, rsi, momentum_window=5):
    rsi_value = rsi(prices, 14)
    momentum = prices[-1] - prices[-momentum_window]
    entry_threshold = 30
    exit_threshold = 70
    position_size = 50
    if rsi_value < entry_threshold and momentum > 0:
        return ("BUY", position_size)
    if rsi_value > exit_threshold:
        return ("SELL", position_size)
    return ("HOLD", 0)
