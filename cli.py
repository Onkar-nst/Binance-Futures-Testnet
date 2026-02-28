#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.
Supports both direct command-line arguments and interactive menu mode.
"""

import argparse
import sys

from colorama import Fore, Style, init as colorama_init

from bot.logging_config import setup_logging
from bot.client import BinanceClient, BinanceClientError
from bot.orders import place_order, format_order_request, format_order_response
from bot.validators import validate_order_params, VALID_SIDES, VALID_ORDER_TYPES

# Initialise colorama for cross-platform color support
colorama_init(autoreset=True)

logger = setup_logging()


# ──────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────
def print_success(msg: str) -> None:
    print(f"\n{Fore.GREEN}{Style.BRIGHT}✅ {msg}{Style.RESET_ALL}")


def print_error(msg: str) -> None:
    print(f"\n{Fore.RED}{Style.BRIGHT}❌ {msg}{Style.RESET_ALL}")


def print_info(msg: str) -> None:
    print(f"{Fore.CYAN}{msg}{Style.RESET_ALL}")


def print_header() -> None:
    header = f"""
{Fore.CYAN}{Style.BRIGHT}
╔══════════════════════════════════════════════════════╗
║     Binance Futures Testnet — Trading Bot  v1.0     ║
╚══════════════════════════════════════════════════════╝
{Style.RESET_ALL}"""
    print(header)


# ──────────────────────────────────────────────────────────────
# Order command (argparse-based)
# ──────────────────────────────────────────────────────────────
def handle_order(args) -> None:
    """Execute a single order from CLI arguments."""
    try:
        # Validate inputs first
        params = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )

        # Print request summary
        request_summary = format_order_request(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
            stop_price=params["stop_price"],
        )
        print(f"\n{Fore.YELLOW}{request_summary}{Style.RESET_ALL}")

        # Initialise client and place order
        client = BinanceClient()
        response = place_order(
            client=client,
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
            stop_price=params["stop_price"],
        )

        # Print response
        response_summary = format_order_response(response)
        print(f"\n{Fore.GREEN}{response_summary}{Style.RESET_ALL}")
        print_success(f"Order placed successfully! Order ID: {response.get('orderId')}")

        logger.info("Order placed successfully  →  orderId=%s", response.get("orderId"))

    except ValueError as exc:
        print_error(f"Validation error: {exc}")
        logger.error("Validation error: %s", exc)
        sys.exit(1)
    except BinanceClientError as exc:
        print_error(f"API error: {exc}")
        logger.error("API error: %s", exc)
        sys.exit(1)
    except Exception as exc:
        print_error(f"Unexpected error: {exc}")
        logger.exception("Unexpected error during order placement")
        sys.exit(1)


# ──────────────────────────────────────────────────────────────
# Account command
# ──────────────────────────────────────────────────────────────
def handle_account(args) -> None:
    """Show account balances."""
    try:
        client = BinanceClient()
        info = client.get_account_info()

        print(f"\n{Fore.CYAN}{'─' * 50}")
        print(f"  Account Information")
        print(f"{'─' * 50}{Style.RESET_ALL}")

        # Show non-zero balances
        assets = info.get("assets", [])
        has_balance = False
        for asset in assets:
            wallet = float(asset.get("walletBalance", 0))
            if wallet > 0:
                has_balance = True
                name = asset.get("asset", "?")
                available = asset.get("availableBalance", "0")
                print(f"  {Fore.WHITE}{name:<10}{Style.RESET_ALL} "
                      f"Wallet: {Fore.GREEN}{wallet:<15.4f}{Style.RESET_ALL} "
                      f"Available: {Fore.GREEN}{float(available):<15.4f}{Style.RESET_ALL}")

        if not has_balance:
            print(f"  {Fore.YELLOW}No balances found.{Style.RESET_ALL}")

        print(f"{Fore.CYAN}{'─' * 50}{Style.RESET_ALL}")
        logger.info("Account info retrieved successfully")

    except BinanceClientError as exc:
        print_error(f"API error: {exc}")
        logger.error("API error: %s", exc)
        sys.exit(1)
    except Exception as exc:
        print_error(f"Unexpected error: {exc}")
        logger.exception("Unexpected error fetching account info")
        sys.exit(1)


# ──────────────────────────────────────────────────────────────
# Interactive mode (bonus)
# ──────────────────────────────────────────────────────────────
def handle_interactive(args) -> None:
    """Interactive menu-driven order placement."""
    print_header()
    print_info("  Interactive order placement mode. Type 'quit' to exit.\n")

    try:
        client = BinanceClient()
    except ValueError as exc:
        print_error(str(exc))
        sys.exit(1)

    while True:
        try:
            print(f"\n{Fore.CYAN}{'═' * 50}{Style.RESET_ALL}")

            # Symbol
            symbol = input(f"  {Fore.WHITE}Symbol{Style.RESET_ALL} (e.g. BTCUSDT): ").strip()
            if symbol.lower() == "quit":
                break

            # Side
            side = input(f"  {Fore.WHITE}Side{Style.RESET_ALL} ({'/'.join(VALID_SIDES)}): ").strip()
            if side.lower() == "quit":
                break

            # Order type
            type_display = " / ".join(VALID_ORDER_TYPES)
            order_type = input(f"  {Fore.WHITE}Order Type{Style.RESET_ALL} ({type_display}): ").strip()
            if order_type.lower() == "quit":
                break

            # Quantity
            quantity = input(f"  {Fore.WHITE}Quantity{Style.RESET_ALL}: ").strip()
            if quantity.lower() == "quit":
                break

            # Price (conditional)
            price = None
            ot_upper = order_type.strip().upper()
            if ot_upper in ("LIMIT", "STOP_LIMIT"):
                price = input(f"  {Fore.WHITE}Price{Style.RESET_ALL}: ").strip()
                if price.lower() == "quit":
                    break

            # Stop price (conditional)
            stop_price = None
            if ot_upper == "STOP_LIMIT":
                stop_price = input(f"  {Fore.WHITE}Stop Price{Style.RESET_ALL}: ").strip()
                if stop_price.lower() == "quit":
                    break

            # Validate
            params = validate_order_params(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                stop_price=stop_price,
            )

            # Confirm
            request_summary = format_order_request(
                symbol=params["symbol"],
                side=params["side"],
                order_type=params["order_type"],
                quantity=params["quantity"],
                price=params["price"],
                stop_price=params["stop_price"],
            )
            print(f"\n{Fore.YELLOW}{request_summary}{Style.RESET_ALL}")

            confirm = input(f"\n  {Fore.WHITE}Confirm order? (y/n): {Style.RESET_ALL}").strip().lower()
            if confirm != "y":
                print_info("  Order cancelled.")
                continue

            # Place order
            response = place_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                order_type=params["order_type"],
                quantity=params["quantity"],
                price=params["price"],
                stop_price=params["stop_price"],
            )

            response_summary = format_order_response(response)
            print(f"\n{Fore.GREEN}{response_summary}{Style.RESET_ALL}")
            print_success(f"Order placed successfully! Order ID: {response.get('orderId')}")

        except ValueError as exc:
            print_error(f"Validation error: {exc}")
        except BinanceClientError as exc:
            print_error(f"API error: {exc}")
        except KeyboardInterrupt:
            print("\n")
            break
        except Exception as exc:
            print_error(f"Unexpected error: {exc}")
            logger.exception("Error in interactive mode")

    print_info("\n  Goodbye! 👋\n")


# ──────────────────────────────────────────────────────────────
# CLI parser
# ──────────────────────────────────────────────────────────────
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Binance Futures Testnet Trading Bot — Place orders from the command line.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  # Market order
  python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit order
  python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000

  # Stop-limit order
  python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 90000 --stop-price 91000

  # Interactive mode
  python cli.py interactive

  # Check account balance
  python cli.py account
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # ── order subcommand ─────────────────────────────────────
    order_parser = subparsers.add_parser("order", help="Place a single order")
    order_parser.add_argument(
        "--symbol", required=True, help="Trading pair symbol (e.g. BTCUSDT)"
    )
    order_parser.add_argument(
        "--side", required=True, choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL"
    )
    order_parser.add_argument(
        "--type", required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
        help="Order type: MARKET, LIMIT, or STOP_LIMIT"
    )
    order_parser.add_argument(
        "--quantity", required=True, type=float, help="Order quantity"
    )
    order_parser.add_argument(
        "--price", type=float, default=None, help="Limit price (required for LIMIT/STOP_LIMIT)"
    )
    order_parser.add_argument(
        "--stop-price", type=float, default=None,
        help="Stop/trigger price (required for STOP_LIMIT)"
    )
    order_parser.set_defaults(func=handle_order)

    # ── interactive subcommand ───────────────────────────────
    interactive_parser = subparsers.add_parser(
        "interactive", help="Interactive menu-driven order placement"
    )
    interactive_parser.set_defaults(func=handle_interactive)

    # ── account subcommand ───────────────────────────────────
    account_parser = subparsers.add_parser("account", help="Show account balances")
    account_parser.set_defaults(func=handle_account)

    return parser


# ──────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────
def main() -> None:
    print_header()
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    args.func(args)


if __name__ == "__main__":
    main()
