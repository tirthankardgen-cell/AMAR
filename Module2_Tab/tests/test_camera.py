"""Exercise the Raspberry Pi CSI camera backend without a sensor."""

import pathlib
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import media
from media import (
    Camera,
    camera_permission_result,
    camera_permission_state,
    make_camera,
)


def jpeg(size=64):
    return b"\xff\xd8" + b"\x11" * (size - 4) + b"\xff\xd9"


class Stub:
    """Only the Store surface a camera backend needs."""

    def __init__(self, media):
        self.media = pathlib.Path(media)

    def space(self, _need):
        return None


class Stream:
    def __init__(self, data):
        self.data = data

    def read1(self, _size):
        data, self.data = self.data, b""
        return data


class PiCameraTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = Stub(self.tmp.name)

    def test_still_invokes_rpicam_still_and_writes_the_original(self):
        image = jpeg(300)
        calls = []

        def run(command, **kwargs):
            calls.append((command, kwargs))
            path = pathlib.Path(command[command.index("-o") + 1])
            path.write_bytes(image)

            class Done:
                returncode = 0

            return Done()

        with patch.object(media.subprocess, "run", run):
            result = Camera(self.store).still(92)
        self.assertEqual(len(calls), 1)
        command, kwargs = calls[0]
        self.assertEqual(command[0], "rpicam-still")
        self.assertIn("1600", command)
        self.assertIn("1200", command)
        self.assertEqual(command[command.index("--rotation") + 1], "180")
        self.assertIn("92", command)
        self.assertEqual(kwargs["timeout"], 12)
        path = pathlib.Path(result["path"])
        self.assertEqual(path.parent, self.store.media)
        self.assertEqual(path.read_bytes(), image)
        self.assertEqual(sorted(result), ["at", "id", "path"])

    def test_still_reports_failure_and_removes_partial_file(self):
        class Failed:
            returncode = 1

        with (
            patch.object(media.subprocess, "run", return_value=Failed()) as run,
            patch.object(media.time, "sleep"),
        ):
            with self.assertRaises(OSError):
                Camera(self.store).still(90)
        self.assertEqual(run.call_count, 2)
        self.assertEqual(list(self.store.media.glob("*.jpg")), [])

    def test_still_timeout_is_reported_as_unavailable(self):
        with patch.object(
            media.subprocess, "run", side_effect=media.subprocess.TimeoutExpired("x", 12)
        ):
            with self.assertRaises(OSError):
                Camera(self.store).still(90)

    def test_preview_decodes_jpeg_frames_from_the_stream(self):
        image = jpeg(120)
        camera = Camera(self.store)
        stream = Stream(b"noise" + image + image + b"tail")
        camera.generation = 7
        with patch.object(
            media.select, "select", lambda *_a, **_k: ([stream], [], [])
        ):
            camera._read_preview(stream, 7)
        self.assertEqual(camera.frame, image)

    def test_preview_rejects_stale_generation(self):
        camera = Camera(self.store)
        stream = Stream(jpeg())
        camera.generation = 8
        with patch.object(
            media.select, "select", lambda *_a, **_k: ([stream], [], [])
        ):
            camera._read_preview(stream, 7)
        self.assertIsNone(camera.frame)

    def test_missing_rpicam_binary_sets_preview_error(self):
        camera = Camera(self.store)
        calls = []

        def missing(command, **kwargs):
            calls.append(command)
            raise OSError("not found")

        with patch.object(media.subprocess, "Popen", side_effect=missing):
            camera.preview()
            deadline = time.monotonic() + 2
            while not camera.preview_error and time.monotonic() < deadline:
                time.sleep(0.01)
        self.assertEqual(
            camera.preview_error,
            "Camera unavailable. Check the connection and retry.",
        )
        command = calls[0]
        self.assertEqual(command[0], "rpicam-vid")
        self.assertEqual(command[command.index("--framerate") + 1], "10")
        self.assertEqual(command[command.index("--quality") + 1], "75")
        self.assertEqual(command[command.index("--rotation") + 1], "180")
        self.assertIn("480", command)
        self.assertIn("320", command)

    def test_stop_clears_frame_and_invalidates_capture(self):
        camera = Camera(self.store)
        camera.frame = jpeg()
        before = camera.generation
        camera.stop()
        self.assertEqual(camera.generation, before + 1)
        self.assertIsNone(camera.frame)


class CameraSelection(unittest.TestCase):
    def test_pi_camera_is_the_only_backend(self):
        stub = Stub(tempfile.gettempdir())
        self.assertIsInstance(make_camera(stub), Camera)
        self.assertIsInstance(make_camera(stub, {}), Camera)
        for legacy in (
            {"camera_source": "esp32"},
            {
                "camera_source": "esp32",
                "camera_device": "/dev/serial0",
                "camera_baud": 921600,
            },
        ):
            self.assertIsInstance(make_camera(stub, legacy), Camera)

    def test_pi_camera_reports_its_ratio_set_and_no_lamp(self):
        camera = Camera(Stub(tempfile.gettempdir()))
        self.assertEqual(camera.ratios, ("4:3",))
        self.assertFalse(camera.supports_lamp)
        with self.assertRaises(OSError):
            camera.lamp(True)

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
