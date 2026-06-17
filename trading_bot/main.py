import argparse
import logging
import os
from pathlib import Path
from typing import Tuple

from trading_bot.client import BinanceFuturesClient
from trading_bot.cli import confirm_order, prompt_main_menu, prompt_repeat
from trading_bot.orders import OrderManager

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "trading_bot.log"


def setup_logging():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def get_api_credentials() -> Tuple[str, str]:
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        raise RuntimeError("BINANCE_API_KEY and BINANCE_API_SECRET must be set in environment variables")
    return api_key, api_secret


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simplified Binance Futures Trading Bot")
    parser.add_argument("--interactive", action="store_true", help="Run interactive CLI prompts")
    parser.add_argument("--order-type", choices=["market", "limit", "stop-limit", "twap"], help="Order type")
    parser.add_argument("--symbol", help="Trading symbol, e.g. BTCUSDT")
    parser.add_argument("--side", choices=["BUY", "SELL"], help="Order side")
    parser.add_argument("--quantity", type=float, help="Order quantity")
    parser.add_argument("--price", type=float, help="Required for limit and stop-limit orders")
    parser.add_argument("--stop-price", type=float, help="Required for stop-limit orders")
    parser.add_argument("--slices", type=int, help="Number of slices for TWAP orders")
    parser.add_argument("--duration", type=float, help="Total duration in seconds for TWAP orders")
    return parser.parse_args()


def validate_args(args: argparse.Namespace) -> None:
    if args.quantity is None or args.quantity <= 0:
        raise ValueError("--quantity must be provided and greater than zero")
    if not args.symbol:
        raise ValueError("--symbol is required")
    if not args.order_type:
        raise ValueError("--order-type is required")
    if args.order_type == "limit" and (args.price is None or args.price <= 0):
        raise ValueError("--price must be provided and greater than zero for limit orders")
    if args.order_type == "stop-limit":
        if args.price is None or args.price <= 0:
            raise ValueError("--price must be provided and greater than zero for stop-limit orders")
        if args.stop_price is None or args.stop_price <= 0:
            raise ValueError("--stop-price must be provided and greater than zero for stop-limit orders")
    if args.order_type == "twap":
        if args.slices is None or args.slices <= 0:
            raise ValueError("--slices must be provided and greater than zero for TWAP orders")
        if args.duration is None or args.duration <= 0:
            raise ValueError("--duration must be provided and greater than zero for TWAP orders")


def main() -> int:
    setup_logging()
    logger = logging.getLogger("trading_bot")

    try:
        args = parse_args()
        api_key, api_secret = get_api_credentials()
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        manager = OrderManager(client)

        if args.interactive:
            while True:
                args = prompt_main_menu()
                if not confirm_order(args):
                    logger.info("Interactive order cancelled by user")
                    print("Order cancelled.")
                    if prompt_repeat():
                        continue
                    return 0

                validate_args(args)
                if args.order_type == "market":
                    result = manager.send_market_order(symbol=args.symbol, side=args.side, quantity=args.quantity)
                elif args.order_type == "limit":
                    result = manager.send_limit_order(symbol=args.symbol, side=args.side, quantity=args.quantity, price=args.price)
                elif args.order_type == "stop-limit":
                    result = manager.send_stop_limit_order(
                        symbol=args.symbol,
                        side=args.side,
                        quantity=args.quantity,
                        stop_price=args.stop_price,
                        price=args.price,
                    )
                else:
                    result = manager.send_twap_order(
                        symbol=args.symbol,
                        side=args.side,
                        quantity=args.quantity,
                        slices=args.slices,
                        duration=args.duration,
                    )

                logger.info("Order result: %s", result)
                print(result)
                if prompt_repeat():
                    continue
                return 0

        validate_args(args)
        if args.order_type == "market":
            result = manager.send_market_order(symbol=args.symbol, side=args.side, quantity=args.quantity)
        elif args.order_type == "limit":
            result = manager.send_limit_order(symbol=args.symbol, side=args.side, quantity=args.quantity, price=args.price)
        elif args.order_type == "stop-limit":
            result = manager.send_stop_limit_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                stop_price=args.stop_price,
                price=args.price,
            )
        else:
            result = manager.send_twap_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                slices=args.slices,
                duration=args.duration,
            )

        logger.info("Order result: %s", result)
        print(result)
        return 0
    except Exception as exc:
        logger.exception("Failed to execute trading command")
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
