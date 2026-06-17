import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

logger = logging.getLogger(__name__)

class BinanceFuturesClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str, recv_window: int = 5000):
        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.recv_window = recv_window
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/json"
        })

    def _sign(self, params: Dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        return hmac.new(self.api_secret, query_string.encode("utf-8"), hashlib.sha256).hexdigest()

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        sign: bool = True,
    ) -> Dict[str, Any]:
        if params is None:
            params = {}

        if sign:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = params.get("recvWindow", self.recv_window)
            params["signature"] = self._sign(params)

        url = f"{self.BASE_URL}{path}"
        try:
            logger.debug("Request %s %s %s", method, url, params)
            response = self.session.request(method, url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            logger.debug("Response %s", data)
            return data
        except requests.exceptions.RequestException as exc:
            logger.error("API request failed %s %s %s", method, url, exc)
            raise
        except ValueError:
            logger.error("Failed to parse JSON response from %s", url)
            raise

    def get_time(self) -> Dict[str, Any]:
        return self._request("GET", "/fapi/v1/time", sign=False)

    def get_exchange_info(self) -> Dict[str, Any]:
        return self._request("GET", "/fapi/v1/exchangeInfo", sign=False)

    def place_market_order(self, symbol: str, side: str, quantity: float, position_side: str = "BOTH") -> Dict[str, Any]:
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
            "positionSide": position_side,
        }
        return self._request("POST", "/fapi/v1/order", params)

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = "GTC",
        position_side: str = "BOTH",
    ) -> Dict[str, Any]:
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "quantity": quantity,
            "price": price,
            "timeInForce": time_in_force,
            "positionSide": position_side,
        }
        return self._request("POST", "/fapi/v1/order", params)

    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        stop_price: float,
        price: float,
        time_in_force: str = "GTC",
        position_side: str = "BOTH",
    ) -> Dict[str, Any]:
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "quantity": quantity,
            "price": price,
            "stopPrice": stop_price,
            "timeInForce": time_in_force,
            "positionSide": position_side,
        }
        return self._request("POST", "/fapi/v1/order", params)
