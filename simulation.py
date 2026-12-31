"""Deterministic, fictional hourly markets. All values in simulated USD."""
from random import Random

START = 1000
COINS = ("MOKI", "BLOOP", "KIKO", "PUFF", "ZIG", "TOFU")
HOURS = 168


def market():
    rng = Random(42)
    prices = {name: [rng.uniform(.05, .95)] for name in COINS}
    for hour in range(HOURS):
        for series in prices.values():
            series.append(series[-1] * (1 + rng.gauss(.003, .046)))
    return prices


PRICES = market()


def simulate(size=50, trigger=5):
    if size not in (25, 50, 100) or trigger not in (3, 5, 7):
        raise ValueError("Unsupported probe")
    cash = START
    positions = {}
    trades = []
    curve = [START]
    peak = START
    drawdown = 0
    for hour in range(1, HOURS + 1):
        for coin, series in PRICES.items():
            price = series[hour]
            if coin in positions:
                position = positions[coin]
                change = price / position["entry"] - 1
                if change >= .15:
                    reason = "Target"
                elif change <= -.08:
                    reason = "Stop"
                elif hour - position["opened"] >= 12:
                    reason = "Timeout"
                else:
                    continue
                trades.append({**positions.pop(coin), "exit": price, "closed": hour,
                               "reason": reason, "pnl": size * change})
                cash += size * (1 + change)
            elif cash >= size and price / series[hour - 1] >= 1 + trigger / 100:
                cash -= size
                positions[coin] = dict(coin=coin, opened=hour, entry=price)

        equity = cash
        for coin, position in positions.items():
            mark = PRICES[coin][hour]
            value = size * mark / position["entry"]
            equity += value
        peak = max(peak, equity)
        drawdown = max(drawdown, 100 * (1 - equity / peak))
        curve.append(equity)

    for coin, position in positions.items():
        mark = PRICES[coin][-1]
        position.update(mark=mark, pnl=size * (mark / position["entry"] - 1))
    wins = sum(t["pnl"] > 0 for t in trades)
    return dict(size=size, trigger=trigger, positions=list(positions.values()),
                trades=trades[::-1], cash=cash, curve=curve, pnl=curve[-1] - START,
                wins=wins, winRate=100 * wins / len(trades) if trades else None,
                drawdown=drawdown)
