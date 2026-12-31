# Kantor Paper Trade

Explore a momentum strategy with $1,000 of virtual cash and six fictional memecoins. Everything runs on your computer using Python 3.10+ and a modern browser. No dependencies or external data required.

## Run locally

From the extracted project directory run one command.

    python3 server.py

Open http://127.0.0.1:8080 in your browser. On Windows use `py -3 server.py`. Stop with Ctrl+C.

## Dashboard

The top row shows marked equity, total P&L, win rate and maximum drawdown. Move across the purple curve for hourly values. Use **Open positions** to inspect mark prices and unrealized results or **Trade history** to review exits and realized results. H means hours since the start and D means days. All amounts are simulated USD.

Choose an order size ($25, $50 or $100) and hourly gain threshold (3%, 5% or 7%). Click **Run simulation** to replay the same seven synthetic days from scratch. The applied settings appear below the button. Refresh to restore defaults.

- Each hour, enter a flat coin at the observed price if its gain meets the threshold and cash covers the order. Hold at most one position per coin.
- Exit at the first hourly observation reaching +15% or −8%, or after 12 hours. Prices can overshoot. A coin cannot reenter during its exit hour.
- Equity equals cash plus open market value. P&L includes open gains and losses. Win rate counts profitable exits among all closed trades. Drawdown is the largest percentage drop from a running equity peak.
- The fictional paths use a fixed random seed. Same-price execution, fractional units and zero costs simplify the example. There is no slippage or liquidity model. This educational simulation is not financial advice or evidence of future performance.

## Read-only API and tests

The loopback server serves only the dashboard, its two assets and `GET /api/demo?size=50&trigger=5`. The JSON includes the equity series, open positions and completed trades. Requests are independent and do not save changes. There is no brokerage or blockchain integration.

Run `python3 -m unittest -v` for offline accounting and local HTTP checks.

## License

MIT. See LICENSE.
