import unittest
from trading_bot.bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_positive_number,
    validate_order_inputs
)

class TestValidators(unittest.TestCase):
    
    def test_validate_symbol(self):
        # Valid cases
        self.assertEqual(validate_symbol("BTCUSDT"), "BTCUSDT")
        self.assertEqual(validate_symbol("ethusdt"), "ETHUSDT")
        self.assertEqual(validate_symbol(" 1000shibusdt "), "1000SHIBUSDT")
        
        # Invalid cases
        with self.assertRaises(ValueError):
            validate_symbol("")
        with self.assertRaises(ValueError):
            validate_symbol("BTC-USDT") # contains dash
        with self.assertRaises(ValueError):
            validate_symbol("AB") # too short

    def test_validate_side(self):
        # Valid cases
        self.assertEqual(validate_side("BUY"), "BUY")
        self.assertEqual(validate_side("sell"), "SELL")
        self.assertEqual(validate_side(" BUY "), "BUY")
        
        # Invalid cases
        with self.assertRaises(ValueError):
            validate_side("HOLD")
        with self.assertRaises(ValueError):
            validate_side("")

    def test_validate_order_type(self):
        # Valid cases
        self.assertEqual(validate_order_type("MARKET"), "MARKET")
        self.assertEqual(validate_order_type("limit"), "LIMIT")
        self.assertEqual(validate_order_type("stop_market"), "STOP_MARKET")
        
        # Invalid cases
        with self.assertRaises(ValueError):
            validate_order_type("INVALID")
        with self.assertRaises(ValueError):
            validate_order_type("")

    def test_validate_positive_number(self):
        # Valid cases
        self.assertEqual(validate_positive_number("12.34", "test"), 12.34)
        self.assertEqual(validate_positive_number(100, "test"), 100.0)
        
        # Invalid cases
        with self.assertRaises(ValueError):
            validate_positive_number(None, "test")
        with self.assertRaises(ValueError):
            validate_positive_number("-1.5", "test")
        with self.assertRaises(ValueError):
            validate_positive_number("abc", "test")

    def test_validate_order_inputs_market(self):
        # Market orders only need symbol, side, type, quantity
        res = validate_order_inputs(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity="0.05"
        )
        self.assertEqual(res["symbol"], "BTCUSDT")
        self.assertEqual(res["side"], "BUY")
        self.assertEqual(res["type"], "MARKET")
        self.assertEqual(res["quantity"], 0.05)
        self.assertIsNone(res["price"])
        self.assertIsNone(res["stop_price"])

    def test_validate_order_inputs_limit(self):
        # Limit orders must have price
        res = validate_order_inputs(
            symbol="ETHUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity="1.2",
            price="3500.50"
        )
        self.assertEqual(res["type"], "LIMIT")
        self.assertEqual(res["price"], 3500.5)
        
        # Missing price raises ValueError
        with self.assertRaises(ValueError):
            validate_order_inputs(
                symbol="ETHUSDT",
                side="SELL",
                order_type="LIMIT",
                quantity="1.2"
            )

    def test_validate_order_inputs_stop_market(self):
        # Stop market orders must have stop_price
        res = validate_order_inputs(
            symbol="SOLUSDT",
            side="BUY",
            order_type="STOP_MARKET",
            quantity="10",
            stop_price="150"
        )
        self.assertEqual(res["type"], "STOP_MARKET")
        self.assertEqual(res["stop_price"], 150.0)
        
        # Missing stop_price raises ValueError
        with self.assertRaises(ValueError):
            validate_order_inputs(
                symbol="SOLUSDT",
                side="BUY",
                order_type="STOP_MARKET",
                quantity="10"
            )

    def test_validate_order_inputs_stop_limit(self):
        # Stop limit orders must have both price and stop_price
        res = validate_order_inputs(
            symbol="SOLUSDT",
            side="BUY",
            order_type="STOP_LIMIT",
            quantity="10",
            price="148",
            stop_price="150"
        )
        self.assertEqual(res["price"], 148.0)
        self.assertEqual(res["stop_price"], 150.0)
        
        # Missing price or stop_price raises ValueError
        with self.assertRaises(ValueError):
            validate_order_inputs(
                symbol="SOLUSDT",
                side="BUY",
                order_type="STOP_LIMIT",
                quantity="10",
                price="148"
            )
        with self.assertRaises(ValueError):
            validate_order_inputs(
                symbol="SOLUSDT",
                side="BUY",
                order_type="STOP_LIMIT",
                quantity="10",
                stop_price="150"
            )

if __name__ == "__main__":
    unittest.main()
