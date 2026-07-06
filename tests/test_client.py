import unittest
from unittest.mock import MagicMock, patch
from binance.exceptions import BinanceAPIException
from trading_bot.bot.client import BinanceFuturesClient, BinanceAPIError
from trading_bot.bot.orders import parse_order_response, place_futures_order

class TestBinanceClientAndOrders(unittest.TestCase):
    
    def setUp(self):
        self.api_key = "test_api_key"
        self.api_secret = "test_api_secret"
        # Patch sync_time on initialization to prevent real API calls
        with patch.object(BinanceFuturesClient, 'sync_time') as mock_sync:
            self.client = BinanceFuturesClient(self.api_key, self.api_secret)

    @patch('binance.client.Client.futures_create_order')
    def test_create_order_success(self, mock_create_order):
        # Mock successful library response
        mock_create_order.return_value = {"orderId": 12345, "status": "FILLED"}
        
        res = self.client.create_order(symbol="BTCUSDT", side="BUY", type="MARKET", quantity="0.001")
        self.assertEqual(res["orderId"], 12345)
        self.assertEqual(res["status"], "FILLED")
        
        # Verify call parameters
        mock_create_order.assert_called_once_with(
            symbol="BTCUSDT", side="BUY", type="MARKET", quantity="0.001"
        )

    @patch('binance.client.Client.futures_create_order')
    def test_create_order_api_exception(self, mock_create_order):
        # Mock API Exception
        response_mock = MagicMock()
        response_mock.status_code = 400
        response_mock.text = '{"code": -2019, "msg": "Margin is insufficient."}'
        response_mock.json.return_value = {"code": -2019, "msg": "Margin is insufficient."}
        
        mock_create_order.side_effect = BinanceAPIException(response_mock, 400, '{"code": -2019, "msg": "Margin is insufficient."}')
        
        with self.assertRaises(BinanceAPIError) as ctx:
            self.client.create_order(symbol="BTCUSDT", side="BUY", type="MARKET", quantity="100.0")
            
        self.assertEqual(ctx.exception.code, -2019)
        self.assertEqual(ctx.exception.message, "Margin is insufficient.")

    @patch('binance.client.Client.futures_create_algo_order')
    def test_create_algo_order_success(self, mock_create_algo_order):
        # Mock successful library response
        mock_create_algo_order.return_value = {"algoId": 88888, "algoStatus": "NEW"}
        
        res = self.client.create_algo_order(symbol="BTCUSDT", side="BUY", type="STOP_MARKET", quantity="0.001", triggerPrice="68000")
        self.assertEqual(res["algoId"], 88888)
        self.assertEqual(res["algoStatus"], "NEW")
        
        mock_create_algo_order.assert_called_once_with(
            symbol="BTCUSDT", side="BUY", type="STOP_MARKET", quantity="0.001", triggerPrice="68000"
        )

    def test_parse_order_response_standard(self):
        raw_response = {
            "symbol": "BTCUSDT",
            "orderId": 98765,
            "clientOrderId": "custom_id",
            "side": "BUY",
            "type": "LIMIT",
            "status": "NEW",
            "executedQty": "0.0000",
            "origQty": "0.0010",
            "price": "60000.00",
            "avgPrice": "0.00"
        }
        parsed = parse_order_response(raw_response)
        self.assertEqual(parsed["orderId"], 98765)
        self.assertEqual(parsed["status"], "NEW")
        self.assertEqual(parsed["executedQty"], "0.0000")
        self.assertEqual(parsed["avgPrice"], "0.00")
        self.assertEqual(parsed["stopPrice"], "N/A")

    def test_parse_order_response_algo(self):
        raw_algo_response = {
            "symbol": "BTCUSDT",
            "algoId": 88888,
            "clientAlgoId": "custom_algo_id",
            "side": "BUY",
            "orderType": "STOP_MARKET",
            "algoStatus": "NEW",
            "quantity": "0.0010",
            "triggerPrice": "68000.00",
            "price": "0.00"
        }
        parsed = parse_order_response(raw_algo_response)
        self.assertEqual(parsed["orderId"], 88888)
        self.assertEqual(parsed["status"], "NEW")
        self.assertEqual(parsed["type"], "STOP_MARKET")
        self.assertEqual(parsed["executedQty"], "0.00 (Trigger Order)")
        self.assertEqual(parsed["stopPrice"], "68000.00")

    @patch.object(BinanceFuturesClient, 'create_order')
    @patch.object(BinanceFuturesClient, 'create_algo_order')
    def test_place_futures_order_routing(self, mock_create_algo, mock_create_order):
        # Place LIMIT order (standard)
        place_futures_order(self.client, "BTCUSDT", "BUY", "LIMIT", 0.01, price=60000)
        mock_create_order.assert_called_once_with(
            symbol="BTCUSDT",
            side="BUY",
            type="LIMIT",
            quantity="0.01",
            newOrderRespType="RESULT",
            price="60000",
            timeInForce="GTC"
        )
        
        # Place STOP_MARKET order (algo)
        place_futures_order(self.client, "BTCUSDT", "BUY", "STOP_MARKET", 0.01, stop_price=68000)
        mock_create_algo.assert_called_once_with(
            algoType="CONDITIONAL",
            symbol="BTCUSDT",
            side="BUY",
            type="STOP_MARKET",
            quantity="0.01",
            triggerPrice="68000",
            workingType="CONTRACT_PRICE"
        )

if __name__ == "__main__":
    unittest.main()
