import logging
import time
from typing import Any, Dict
from .client import BinanceFuturesClient

logger = logging.getLogger(__name__)

class OrderManager:
    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def send_market_order(self, symbol: str, side: str, quantity: float, position_side: str = "BOTH") -> Dict[str, Any]:
        logger.info("Sending market order: %s %s %s", side, symbol, quantity)
        return self.client.place_market_order(symbol=symbol, side=side, quantity=quantity, position_side=position_side)

    def send_limit_order(self, symbol: str, side: str, quantity: float, price: float, position_side: str = "BOTH") -> Dict[str, Any]:
        logger.info("Sending limit order: %s %s %s at %s", side, symbol, quantity, price)
        return self.client.place_limit_order(symbol=symbol, side=side, quantity=quantity, price=price, position_side=position_side)

    def send_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        stop_price: float,
        price: float,
        position_side: str = "BOTH",
    ) -> Dict[str, Any]:
        logger.info(
            "Sending stop-limit order: %s %s %s stop=%s limit=%s",
            side,
            symbol,
            quantity,
            stop_price,
            price,
        )
        return self.client.place_stop_limit_order(
            symbol=symbol,
            side=side,
            quantity=quantity,
            stop_price=stop_price,
            price=price,
            position_side=position_side,
        )

    def send_twap_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        slices: int,
        duration: float,
        position_side: str = "BOTH",
    ) -> Dict[str, Any]:
        logger.info(
            "Sending TWAP order: %s %s %s over %s seconds in %s slices",
            side,
            symbol,
            quantity,
            duration,
            slices,
        )

        results = []
        per_slice = quantity / slices
        for slice_index in range(1, slices + 1):
            if slice_index == slices:
                slice_quantity = round(quantity - per_slice * (slices - 1), 8)
            else:
                slice_quantity = round(per_slice, 8)

            logger.info("TWAP slice %s/%s: quantity=%s", slice_index, slices, slice_quantity)
            results.append(
                self.client.place_market_order(
                    symbol=symbol,
                    side=side,
                    quantity=slice_quantity,
                    position_side=position_side,
                )
            )
            if slice_index < slices:
                time.sleep(duration / slices)

        return {
            "orderType": "TWAP",
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
            "slices": slices,
            "duration": duration,
            "results": results,
        }
