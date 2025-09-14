import heapq
from collections import defaultdict
import time
from typing import List, Dict, Any, Set

class MatchingEngine:
    def __init__(self):
        self.buy_orders: Dict[str, List] = defaultdict(list)
        self.sell_orders: Dict[str, List] = defaultdict(list)
        self.cancelled_orders: Set[int] = set() # <-- Add this line

    def cancel_order(self, order_id: int):
        """Adds an order ID to the set of cancelled orders."""
        self.cancelled_orders.add(order_id)

    def process_order(self, order: Any) -> List[Dict]:
        """Processes an incoming order and returns a list of trades executed."""
        if order.id in self.cancelled_orders:
            order.status = "CANCELED"
            return []
            
        trades = []
        if order.side == "BUY":
            trades = self._match_buy_order(order)
        else:  # SELL
            trades = self._match_sell_order(order)

        if order.quantity > 0:
            self._add_order_to_book(order)
        else:
            order.status = "FILLED"
        return trades

    def _match_buy_order(self, buy_order: Any) -> List[Dict]:
        trades = []
        sell_book = self.sell_orders[buy_order.bond_isin]
        
        while sell_book and buy_order.quantity > 0:
            # Check if the best sell order is cancelled
            if sell_book[0][2].id in self.cancelled_orders:
                heapq.heappop(sell_book)
                continue

            if buy_order.price >= sell_book[0][0]:
                sell_price, _, sell_order = sell_book[0]
                trade_quantity = min(buy_order.quantity, sell_order.quantity)

                trades.append({
                    "price": sell_price, "quantity": trade_quantity,
                    "buy_order_id": buy_order.id, "sell_order_id": sell_order.id
                })

                buy_order.quantity -= trade_quantity
                sell_order.quantity -= trade_quantity

                if sell_order.quantity == 0:
                    heapq.heappop(sell_book)
                    sell_order.status = "FILLED"
            else:
                break # No more matches at this price
        return trades

    def _match_sell_order(self, sell_order: Any) -> List[Dict]:
        trades = []
        buy_book = self.buy_orders[sell_order.bond_isin]

        while buy_book and sell_order.quantity > 0:
            # Check if the best buy order is cancelled
            if buy_book[0][2].id in self.cancelled_orders:
                heapq.heappop(buy_book)
                continue
                
            if -buy_book[0][0] >= sell_order.price:
                buy_price_neg, _, buy_order = buy_book[0]
                buy_price = -buy_price_neg
                trade_quantity = min(sell_order.quantity, buy_order.quantity)

                trades.append({
                    "price": buy_price, "quantity": trade_quantity,
                    "buy_order_id": buy_order.id, "sell_order_id": sell_order.id
                })

                sell_order.quantity -= trade_quantity
                buy_order.quantity -= trade_quantity

                if buy_order.quantity == 0:
                    heapq.heappop(buy_book)
                    buy_order.status = "FILLED"
            else:
                break # No more matches at this price
        return trades

    def _add_order_to_book(self, order: Any):
        timestamp = time.time()
        if order.status != "PARTIALLY_FILLED":
             order.status = "OPEN"

        if order.side == "BUY":
            heapq.heappush(self.buy_orders[order.bond_isin], (-order.price, timestamp, order))
        else:  # SELL
            heapq.heappush(self.sell_orders[order.bond_isin], (order.price, timestamp, order))

matching_engine = MatchingEngine()