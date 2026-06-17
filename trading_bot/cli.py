import argparse
from typing import Any, Iterable


def _prompt_choice(prompt: str, choices: Iterable[str]) -> str:
    choice_map = {str(i + 1): option for i, option in enumerate(choices)}
    while True:
        print(prompt)
        for number, option in choice_map.items():
            print(f"  {number}. {option}")
        selection = input("Select an option: ").strip()
        if selection in choice_map:
            return choice_map[selection]
        print("Invalid selection. Please enter a valid number.")


def _prompt_text(prompt: str, required: bool = True) -> str:
    while True:
        value = input(f"{prompt}: ").strip()
        if value or not required:
            return value
        print("This field is required. Please enter a value.")


def _prompt_float(prompt: str, required: bool = True) -> float:
    while True:
        user_input = input(f"{prompt}: ").strip()
        if not user_input and not required:
            return 0.0
        try:
            value = float(user_input)
            if value <= 0:
                raise ValueError
            return value
        except ValueError:
            print("Please enter a positive number.")


def _prompt_int(prompt: str, min_value: int = 1) -> int:
    while True:
        user_input = input(f"{prompt}: ").strip()
        try:
            value = int(user_input)
            if value < min_value:
                raise ValueError
            return value
        except ValueError:
            print(f"Please enter an integer greater than or equal to {min_value}.")


def _prompt_yes_no(prompt: str) -> bool:
    while True:
        value = input(f"{prompt} [y/n]: ").strip().lower()
        if value in {"y", "yes"}:
            return True
        if value in {"n", "no"}:
            return False
        print("Please enter 'y' or 'n'.")


def prompt_order_parameters() -> argparse.Namespace:
    order_type = _prompt_choice("Order type", ["market", "limit", "stop-limit", "twap"])
    symbol = _prompt_text("Symbol (for example BTCUSDT)")
    side = _prompt_choice("Side", ["BUY", "SELL"])
    quantity = _prompt_float("Quantity")
    price = None
    stop_price = None
    slices = None
    duration = None

    if order_type == "limit":
        price = _prompt_float("Limit price")
    elif order_type == "stop-limit":
        stop_price = _prompt_float("Stop price")
        price = _prompt_float("Limit price")
    elif order_type == "twap":
        slices = _prompt_int("Number of slices")
        duration = _prompt_float("Total duration in seconds")

    namespace = argparse.Namespace(
        order_type=order_type,
        symbol=symbol,
        side=side,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
        slices=slices,
        duration=duration,
        interactive=True,
    )
    return namespace


def confirm_order(args: argparse.Namespace) -> bool:
    print("\nOrder summary:")
    print(f"  Order type: {args.order_type}")
    print(f"  Symbol: {args.symbol}")
    print(f"  Side: {args.side}")
    print(f"  Quantity: {args.quantity}")
    if args.order_type == "limit":
        print(f"  Limit price: {args.price}")
    elif args.order_type == "stop-limit":
        print(f"  Stop price: {args.stop_price}")
        print(f"  Limit price: {args.price}")
    elif args.order_type == "twap":
        print(f"  Duration: {args.duration} seconds")
        print(f"  Slices: {args.slices}")
    print()
    return _prompt_yes_no("Confirm and send this order?")


def prompt_repeat() -> bool:
    return _prompt_yes_no("Do you want to place another order?")


def prompt_main_menu() -> argparse.Namespace:
    print("Welcome to the simplified Binance Futures trading bot.")
    print("You can place a market, limit, stop-limit, or TWAP order using the guided menu.")
    print()
    return prompt_order_parameters()
