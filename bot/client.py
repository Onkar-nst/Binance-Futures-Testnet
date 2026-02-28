"""
Binance Futures Testnet API client.
Handles authentication, request signing, and HTTP communication.
"""

import hashlib
import hmac
import logging
import os
import time
from typing import Any, Optional
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv

logger = logging.getLogger("trading_bot.client")

# ──────────────────────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────────────────────
BASE_URL = "https://testnet.binancefuture.com"
RECV_WINDOW = 5000  # milliseconds


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, status_code: int, code: int, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{code}]: {message} (HTTP {status_code})")


class BinanceClient:
    """
    Lightweight wrapper around the Binance Futures Testnet REST API.

    Usage:
        client = BinanceClient()       # loads keys from .env
        resp = client.place_order(...)
    """

    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        load_dotenv()
        self.api_key = api_key or os.getenv("BINANCE_API_KEY", "")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET", "")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API credentials not found. "
                "Set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file."
            )

        self.base_url = BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.info("BinanceClient initialised  →  %s", self.base_url)

    # ──────────────────────────────────────────────────────────
    # Internal helpers
    # ──────────────────────────────────────────────────────────
    def _generate_signature(self, params: dict) -> str:
        """Create HMAC-SHA256 signature for the given query parameters."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[dict] = None,
        signed: bool = True,
    ) -> dict[str, Any]:
        """
        Send a signed/unsigned HTTP request to the Binance API.

        Args:
            method:   HTTP method (GET, POST, DELETE).
            endpoint: API path, e.g. '/fapi/v1/order'.
            params:   Query/body parameters.
            signed:   Whether to add timestamp + signature.

        Returns:
            Parsed JSON response dict.

        Raises:
            BinanceClientError on API-level errors.
            requests.RequestException on network errors.
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = RECV_WINDOW
            params["signature"] = self._generate_signature(params)

        logger.debug("REQUEST  %s %s  params=%s", method, endpoint, params)

        try:
            response = self.session.request(method, url, params=params)
            data = response.json()
            logger.debug("RESPONSE [%s]  %s", response.status_code, data)

            if response.status_code >= 400:
                error_code = data.get("code", -1)
                error_msg = data.get("msg", "Unknown error")
                logger.error(
                    "API ERROR  %s %s  →  code=%s  msg=%s",
                    method, endpoint, error_code, error_msg,
                )
                raise BinanceClientError(response.status_code, error_code, error_msg)

            return data

        except requests.ConnectionError as exc:
            logger.error("CONNECTION ERROR  %s %s  →  %s", method, endpoint, exc)
            raise
        except requests.Timeout as exc:
            logger.error("TIMEOUT  %s %s  →  %s", method, endpoint, exc)
            raise
        except requests.RequestException as exc:
            logger.error("REQUEST ERROR  %s %s  →  %s", method, endpoint, exc)
            raise

    # ──────────────────────────────────────────────────────────
    # Public API methods
    # ──────────────────────────────────────────────────────────
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> dict[str, Any]:
        """
        Place an order on Binance Futures Testnet.

        Args:
            symbol:        Trading pair, e.g. 'BTCUSDT'.
            side:          'BUY' or 'SELL'.
            order_type:    'MARKET', 'LIMIT', or 'STOP_LIMIT' (sent as STOP).
            quantity:      Order quantity.
            price:         Limit price (required for LIMIT / STOP_LIMIT).
            stop_price:    Trigger price (required for STOP_LIMIT).
            time_in_force: Time-in-force policy (default 'GTC').

        Returns:
            Order response dict from the API.
        """
        # Map our STOP_LIMIT to Binance's STOP type
        api_order_type = "STOP" if order_type == "STOP_LIMIT" else order_type

        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": api_order_type,
            "quantity": str(quantity),
        }

        if order_type in ("LIMIT", "STOP_LIMIT"):
            params["price"] = str(price)
            params["timeInForce"] = time_in_force

        if order_type == "STOP_LIMIT":
            params["stopPrice"] = str(stop_price)

        logger.info(
            "Placing %s %s order  →  %s  qty=%s  price=%s  stopPrice=%s",
            side, order_type, symbol, quantity, price, stop_price,
        )
        return self._request("POST", "/fapi/v1/order", params)

    def get_account_info(self) -> dict[str, Any]:
        """Retrieve account information (balances, positions)."""
        logger.info("Fetching account information")
        return self._request("GET", "/fapi/v2/account")

    def get_symbol_price(self, symbol: str) -> dict[str, Any]:
        """Get the current mark price for a symbol."""
        return self._request("GET", "/fapi/v1/ticker/price", {"symbol": symbol}, signed=False)
