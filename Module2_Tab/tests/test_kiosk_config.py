"""Exercise the kiosk boot configuration without a Pi."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from install_kiosk import kernel_command, merge_settings

UART = ("enable_uart=1", "dtoverlay=miniuart-bt")
COMMENT = "# AMAR Module 2 ESP32-CAM UART on GPIO14 (TXD) and GPIO15 (RXD)"


class BootConfig(unittest.TestCase):
    def test_camera_settings_are_added_once(self):
        board = merge_settings("[all]\narm_64bit=1\n", UART, COMMENT)
        self.assertEqual(board.count("enable_uart=1"), 1)
        self.assertIn("dtoverlay=miniuart-bt", board)
        self.assertIn(COMMENT, board)

    def test_existing_camera_settings_are_left_alone(self):
        original = "[all]\nenable_uart=1\ndtoverlay=miniuart-bt\n"
        self.assertEqual(merge_settings(original, UART, COMMENT), original)

    def test_only_the_missing_setting_is_added(self):
        board = merge_settings("[all]\nenable_uart=1\n", UART, COMMENT)
        self.assertEqual(board.count("enable_uart=1"), 1)
        self.assertEqual(board.count("dtoverlay=miniuart-bt"), 1)

    def test_a_commented_setting_still_counts_as_missing(self):
        board = merge_settings("[all]\n#enable_uart=1\n", UART, COMMENT)
        self.assertEqual(board.count("\nenable_uart=1"), 1)

    def test_kernel_command_frees_the_serial_console(self):
        text = (
            "console=serial0,115200 console=tty1 root=/dev/mmcblk0p2 "
            "video=HDMI-A-1:800x480@60D\n"
        )
        words = kernel_command(text).split()
        self.assertNotIn("console=serial0,115200", words)
        self.assertNotIn("console=tty1", words)
        self.assertIn("console=tty3", words)
        self.assertIn("video=HDMI-A-1:1024x600@60D", words)
        self.assertIn("root=/dev/mmcblk0p2", words)

    def test_kernel_command_drops_the_soc_console(self):
        words = kernel_command("console=ttyAMA0,115200 quiet\n").split()
        self.assertNotIn("console=ttyAMA0,115200", words)
        self.assertIn("quiet", words)

    def test_kernel_command_is_stable(self):
        text = "console=serial0,115200 root=/dev/mmcblk0p2\n"
        once = kernel_command(text)
        self.assertEqual(kernel_command(once), once)


if __name__ == "__main__":
    unittest.main()
