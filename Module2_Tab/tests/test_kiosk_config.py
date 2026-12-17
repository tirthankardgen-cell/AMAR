"""Exercise the kiosk boot configuration without a Pi."""

from pathlib import Path
import json
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from install_kiosk import (
    device_config,
    kernel_command,
    merge_settings,
    remove_esp32_uart,
)

MICROPHONE = ("dtoverlay=adau7002-simple",)
MICROPHONE_COMMENT = "# AMAR Module 2 stereo microphones on I2S GPIO18/19/20"


class BootConfig(unittest.TestCase):
    def test_microphone_settings_are_added_once(self):
        board = merge_settings(
            "[all]\narm_64bit=1\n", MICROPHONE, MICROPHONE_COMMENT
        )
        self.assertEqual(board.count("dtoverlay=adau7002-simple"), 1)
        self.assertIn(MICROPHONE_COMMENT, board)

    def test_existing_microphone_settings_are_left_alone(self):
        original = "[all]\ndtoverlay=adau7002-simple\n"
        self.assertEqual(
            merge_settings(original, MICROPHONE, MICROPHONE_COMMENT), original
        )

    def test_retired_esp32_uart_settings_are_removed(self):
        board = remove_esp32_uart(
            "camera_auto_detect=1\n"
            "\n[all]\n"
            "enable_uart=1\n"
            "\n[all]\n"
            "# AMAR Module 2 ESP32-CAM UART on GPIO14 (TXD) and GPIO15 (RXD)\n"
            "dtoverlay=miniuart-bt\n"
            "\n[all]\n"
            "# keep this overlay\n"
            "dtoverlay=adau7002-simple\n"
        )
        self.assertNotIn("enable_uart=1", board)
        self.assertNotIn("miniuart-bt", board)
        self.assertNotIn("ESP32-CAM", board)
        self.assertIn("camera_auto_detect=1", board)
        self.assertIn("dtoverlay=adau7002-simple", board)
        self.assertIn("# keep this overlay", board)

    def test_retired_uart_removal_is_stable(self):
        once = remove_esp32_uart("[all]\nenable_uart=1\ndtoverlay=miniuart-bt\n")
        self.assertEqual(remove_esp32_uart(once), once)

    def test_device_config_drops_retired_camera_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "device.json"
            path.write_text(
                json.dumps(
                    {
                        "approved": {"height": True},
                        "camera_source": "esp32",
                        "camera_device": "/dev/serial0",
                        "camera_baud": 921600,
                        "buzzer_type": "passive",
                    }
                )
            )
            config = json.loads(device_config(path, {}))
        self.assertEqual(
            config, {"approved": {"height": True}, "buzzer_type": "passive"}
        )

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
