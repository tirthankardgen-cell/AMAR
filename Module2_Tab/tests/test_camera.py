"""Exercise the ESP32-CAM protocol without a board or a serial port."""

import pathlib
import sys
import tempfile
import threading
import time
import unittest
import zlib
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from media import (
    Camera,
    Esp32Camera,
    camera_permission_result,
    camera_permission_state,
    make_camera,
)


def jpeg(size=64):
    return b"\xff\xd8" + b"\x11" * (size - 4) + b"\xff\xd9"


class FakePort:
    """A scripted serial link: one reply per written command line."""

    def __init__(self, handler):
        self.handler = handler
        self.out = bytearray()
        self.written = []

    def reset_input_buffer(self):
        self.out.clear()

    def write(self, data):
        command = data.decode().strip()
        self.written.append(command)
        self.out.extend(self.handler(command))

    def flush(self):
        pass

    def read(self, size=1):
        chunk = bytes(self.out[:size])
        del self.out[:size]
        return chunk

    def close(self):
        pass


class Stub:
    """Only the Store surface a camera backend needs."""

    def __init__(self, media):
        self.media = pathlib.Path(media)

    def space(self, _need):
        return None


class Esp32Protocol(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = Stub(self.tmp.name)

    def camera(self, handler):
        camera = Esp32Camera(self.store, "COM_TEST")
        # Keep a deliberately starved link from stalling the test.
        camera.REPLY_TIMEOUT = 0.3
        port = FakePort(handler)
        patcher = patch.object(Esp32Camera, "_link", lambda _self: port)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(camera.close)
        self.port = port
        return camera

    def test_handshake_ignores_boot_output(self):
        cam = self.camera(
            lambda _c: b"rst:0x1 (POWERON_RESET)\nREADY amar-cam 1.1.0\nPONG 1.1.0\n"
        )
        self.assertEqual(cam.ping(), "1.1.0")
        self.assertEqual(self.port.written, ["PING"])

    def test_info_fields(self):
        line = (
            b"INFO fw=1.1.0 mac=a8:42:e3:56:90:b0 sensor=0x3660 psram=1 heap=298032"
            b" ready=1 size=5 quality=14 lamp=0\n"
        )
        cam = self.camera(lambda _c: line)
        info = cam.info()
        self.assertEqual(info["sensor"], "0x3660")
        self.assertEqual(info["lamp"], "0")
        self.assertEqual(info["fw"], "1.1.0")

    def test_capture_returns_checked_jpeg(self):
        image = jpeg(200)

        def handler(command):
            self.assertEqual(command, "CAP qvga 18")
            return b"IMG %d 320 240 %08x\n" % (len(image), zlib.crc32(image)) + image

        cam = self.camera(handler)
        data, width, height = cam.capture("qvga", 18)
        self.assertEqual((len(data), width, height), (200, 320, 240))
        self.assertEqual(data, image)

    def test_capture_rejects_a_corrupt_image(self):
        image = jpeg(120)
        cam = self.camera(
            lambda _c: b"IMG %d 320 240 %08x\n" % (len(image), 0xDEADBEEF) + image
        )
        with self.assertRaises(OSError):
            cam.capture("qvga", 18)

    def test_capture_rejects_a_truncated_image(self):
        cam = self.camera(lambda _c: b"IMG 400 320 240 00000000\n" + b"\xff\xd8")
        with self.assertRaises(OSError):
            cam.capture("qvga", 18)

    def test_capture_reports_a_refusal(self):
        cam = self.camera(lambda _c: b"ERR size huge\n")
        with self.assertRaises(OSError):
            cam.capture("huge", 18)

    def test_flash_toggles_and_reports_state(self):
        state = {"on": False}

        def handler(command):
            if command == "LAMP 1":
                state["on"] = True
            elif command == "LAMP 0":
                state["on"] = False
            return b"LAMP %d\n" % (1 if state["on"] else 0)

        cam = self.camera(handler)
        self.assertTrue(cam.lamp(True))
        self.assertTrue(cam.lamp_on)
        self.assertFalse(cam.lamp(False))
        self.assertFalse(cam.lamp_on)
        self.assertEqual(self.port.written, ["LAMP 1", "LAMP 0"])

    def test_flash_failure_is_reported(self):
        cam = self.camera(lambda _c: b"ERR lamp 7\n")
        with self.assertRaises(OSError):
            cam.lamp(True)

    def test_still_writes_a_file(self):
        image = jpeg(300)
        cam = self.camera(
            lambda _c: b"IMG %d 2048 1536 %08x\n" % (len(image), zlib.crc32(image))
            + image
        )
        result = cam.still(92)
        path = pathlib.Path(result["path"])
        self.addCleanup(path.unlink, missing_ok=True)
        self.assertEqual(path.parent, self.store.media)
        self.assertEqual(path.read_bytes(), image)
        self.assertEqual(sorted(result), ["at", "id", "path"])

    def test_preview_publishes_frames(self):
        image = jpeg(96)

        def handler(command):
            return b"IMG %d 320 240 %08x\n" % (len(image), zlib.crc32(image)) + image

        cam = self.camera(handler)
        cam.THUMB_INTERVAL = 0.01
        cam.preview()
        deadline = time.monotonic() + 5
        while cam.frame is None and time.monotonic() < deadline:
            time.sleep(0.02)
        frame, error = cam.frame, cam.preview_error
        cam.stop()
        self.assertEqual(frame, image)
        self.assertEqual(error, "")

    def test_stop_cancels_an_in_flight_capture(self):
        cam = self.camera(lambda _c: b"")
        cam.stop()
        with self.assertRaises(OSError):
            cam.still(92, cam.generation - 1)
        self.assertEqual(self.port.written, [])


class CameraSelection(unittest.TestCase):
    def test_csi_stays_the_default(self):
        self.assertIsInstance(make_camera(Stub(tempfile.gettempdir())), Camera)
        self.assertFalse(Camera.supports_lamp)

    def test_esp32_sources_exclude_the_csi_camera(self):
        for source in ("esp32", "esp32cam", "ESP32-CAM", "uart"):
            camera = make_camera(
                Stub(tempfile.gettempdir()),
                {"camera_source": source, "camera_device": "/dev/serial0"},
            )
            self.assertIsInstance(camera, Esp32Camera)
            self.assertTrue(camera.supports_lamp)

    def test_configured_baud_is_used(self):
        camera = make_camera(
            Stub(tempfile.gettempdir()),
            {"camera_source": "esp32", "camera_baud": 460800},
        )
        self.assertEqual(camera.baud, 460800)

    def test_csi_camera_rejects_flash_requests(self):
        with self.assertRaises(OSError):
            Camera(Stub(tempfile.gettempdir())).lamp(True)

    def test_both_backends_report_their_real_ratio_set(self):
        stub = Stub(tempfile.gettempdir())
        self.assertEqual(Camera(stub).ratios, ("4:3",))
        self.assertEqual(Esp32Camera(stub, "COM_TEST").ratios, ("4:3",))

    def test_reading_permission_state_never_requests_access(self):
        self.assertEqual(camera_permission_state(None, {}), "required")
        self.assertEqual(camera_permission_state("", {}), "required")
        self.assertEqual(camera_permission_state("granted", {}), "granted")
        self.assertEqual(
            camera_permission_state("", {"status": "granted"}), "granted"
        )
        self.assertEqual(
            camera_permission_state("", {"status": "denied"}), "denied"
        )
        self.assertEqual(
            camera_permission_state("denied", {"status": "granted"}), "denied"
        )
        self.assertEqual(camera_permission_state(None, {"status": "weird"}), "required")

    def test_explicit_permission_request_reflects_device_policy(self):
        self.assertEqual(camera_permission_result(None), "granted")
        self.assertEqual(camera_permission_result(""), "granted")
        self.assertEqual(camera_permission_result("denied"), "denied")
        self.assertEqual(camera_permission_result("DENIED"), "denied")


if __name__ == "__main__":
    unittest.main()
