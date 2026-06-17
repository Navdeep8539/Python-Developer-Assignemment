# Simplified Binance Futures Trading Bot

This repository contains a simple Python trading bot for Binance Futures Testnet (USDT-M).

## Setup

1. Install Python 3.10+.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set environment variables for your Binance Futures Testnet API credentials.

PowerShell:

```powershell
$env:BINANCE_API_KEY = "your_api_key"
$env:BINANCE_API_SECRET = "your_api_secret"
```

Command Prompt:

```cmd
set BINANCE_API_KEY=your_api_key
set BINANCE_API_SECRET=your_api_secret
```

4. Run a market order from the repository root:

```bash
python -m trading_bot.main --order-type market --symbol BTCUSDT --side BUY --quantity 0.001
```

5. Run a limit order from the repository root:

```bash
python -m trading_bot.main --order-type limit --symbol BTCUSDT --side BUY --quantity 0.001 --price 30000
```

6. Run a stop-limit order from the repository root:

```bash
python -m trading_bot.main --order-type stop-limit --symbol BTCUSDT --side BUY --quantity 0.001 --stop-price 29500 --price 29400
```

7. Run a TWAP order from the repository root:

```bash
python -m trading_bot.main --order-type twap --symbol BTCUSDT --side BUY --quantity 0.001 --slices 4 --duration 60
```

8. Or use the interactive CLI menu:

```bash
python -m trading_bot.main --interactive
```

During interactive mode, the bot will prompt for order details and ask you to confirm before sending. If you decline confirmation, the cancellation is logged in `logs/trading_bot.log`, and you can choose to place another order.

## Available commands

- Market order:
  - `--order-type market`
  - `--symbol` symbol name, e.g. `BTCUSDT`
  - `--side` `BUY` or `SELL`
  - `--quantity` quantity to trade

- Limit order:
  - `--order-type limit`
  - `--symbol` symbol name
  - `--side` `BUY` or `SELL`
  - `--quantity` quantity to trade
  - `--price` order price

## Logging

Logs are written to `logs/trading_bot.log`.

The bot logs API requests, responses, and exceptions.

## Assumptions

- Binance Futures Testnet base URL is `https://testnet.binancefuture.com`.
- API credentials are provided via environment variables.
- This bot supports market, limit, stop-limit, and TWAP USDT-M futures orders.

## Notes

To capture the required deliverables, run at least one market order and one limit order. Each execution appends the request/response details to `logs/trading_bot.log`.
