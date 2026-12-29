"""Module 0 gateway radio configuration: GPIO UART0 instead of a USB carrier."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import main


class ReceiverConfigTests(unittest.TestCase):
    def test_default_and_file_use_gpio_uart0(self):
        self.assertEqual(main.DEFAULTS['port'], '/dev/ttyAMA0')
        saved = json.loads((ROOT/'receiver_config.json').read_text())
        self.assertEqual(saved['port'], '/dev/ttyAMA0')
        config = main.configuration()
        self.assertEqual(config['port'], '/dev/ttyAMA0')
        self.assertEqual(config['baud_rate'], 115200)
        self.assertFalse(config['gateway_api']['enabled'])


if __name__ == '__main__':
    unittest.main()
