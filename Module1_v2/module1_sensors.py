"""Acquisition for the suitcase wiring. Independent workers, no actuator outputs."""
import asyncio
from collections import deque
from concurrent.futures import TimeoutError as FutureTimeout
import copy
import json
import logging
import queue
import re
import socket
import struct
import threading
import time

import main as sensor
from patient_common import utc_now

SCALE_SERVICE = '6e400001-b5a3-f393-e0a9-e50e24dcca9e'
SCALE_COMMAND = '6e400002-b5a3-f393-e0a9-e50e24dcca9e'
SCALE_RESULT = '6e400004-b5a3-f393-e0a9-e50e24dcca9e'
SCALE_MEASUREMENT = '586834b0-a010-48f7-bcf5-a4fd24dcb972'
SCALE_STATUS = ('no_data', 'collecting', 'invalid', 'needs_tare', 'needs_calibration', 'needs_mount', 'ready')
SCALE_PACKET = struct.Struct('<BBBBIIiHH')


class ScaleStream:
    """The ESP32 supplies two independent boot clocks, no UTC or patient identity."""
    def __init__(self):
        self.reset()

    def reset(self):
        self.sequence = None
        self.samples = {}
        self.latest = {}
        self.connection = utc_now()

    def feed(self, packet, now, received_at):
        if len(packet) != SCALE_PACKET.size:
            raise ValueError('Invalid scale packet length')
        version, ws, hs, reserved, wt, ht, grams, mm, seq = SCALE_PACKET.unpack(packet)
        if version != 1 or reserved or max(ws, hs) >= len(SCALE_STATUS):
            raise ValueError('Invalid scale packet')
        self._apply(seq, ws, hs, wt, ht, grams, mm, now, received_at)

    def feed_line(self, text, now, received_at):
        """Accept one `key=value` telemetry line from the Wi-Fi transport.

        The station prints the same line on its serial console, so this is the
        one parser for both transports and the status names stay identical.
        """
        fields = dict(item.split('=', 1) for item in str(text).split() if '=' in item)
        if 'seq' not in fields or 'weight' not in fields or 'height' not in fields:
            raise ValueError('Invalid station line')
        try:
            weight_status = SCALE_STATUS.index(fields['weight'])
            height_status = SCALE_STATUS.index(fields['height'])
        except (KeyError, ValueError):
            raise ValueError('Invalid station line') from None
        grams = 0
        if fields.get('kg') not in (None, 'NA', 'null'):
            try:
                grams = int(round(float(fields['kg']) * 1000))
            except ValueError:
                raise ValueError('Invalid station weight') from None
        millimetres = 0
        if fields.get('height_mm') not in (None, 'NA', 'null'):
            try:
                millimetres = int(fields['height_mm'], 10)
            except ValueError:
                raise ValueError('Invalid station height') from None
        try:
            seq = int(fields.get('seq', '0'), 10)
            weight_ticks = int(fields.get('t_w_ms', '0'), 10)
            height_ticks = int(fields.get('t_d_ms', '0'), 10)
        except ValueError:
            raise ValueError('Invalid station timing') from None
        self._apply(seq, weight_status, height_status, weight_ticks, height_ticks,
                    grams, millimetres, now, received_at)

    def _apply(self, seq, ws, hs, wt, ht, grams, mm, now, received_at):
        delta = None if self.sequence is None else (seq - self.sequence) & 0xffff
        if delta == 0:
            return
        if delta is not None and delta >= 0x8000:
            self.reset()
            delta = None
        self.sequence = seq
        self.latest = dict(sequence=seq, missed_notifications=max(0, (delta or 1)-1),
                           connection_at=self.connection, received_at=received_at)
        for name, status, ticks, value, unit in (
                ('weight', ws, wt, grams/1000, 'kg'), ('height', hs, ht, mm, 'mm')):
            prior = self.samples.get(name)
            # The first notification can repeat an old measurement. Require an
            # advancing sample time before making it eligible for patient capture.
            if prior is None or not ticks:
                stamp = (ticks, now, received_at, False)
            elif ticks == prior[0]:
                stamp = prior
            else:
                stamp = (ticks, now, received_at, 0 < ((ticks-prior[0]) & 0xffffffff) < 0x80000000)
            self.samples[name] = stamp
            self.latest[name] = dict(status=SCALE_STATUS[status], device_ms=ticks, unit=unit,
                                     value=value if status == 6 else None, observed_at=stamp[2])

    def snapshot(self, now, session_start):
        result = copy.deepcopy(self.latest)
        for name in ('weight', 'height'):
            if name not in result:
                result[name] = dict(value=None, status='waiting_for_station', unit='kg' if name == 'weight' else 'mm')
                continue
            _, seen, _, advanced = self.samples[name]
            if not advanced or seen < session_start or now-seen > 2:
                measure = result[name]
                measure['device_status'] = measure['status']
                measure.update(value=None, status='waiting_for_fresh_sample')
        return result


def validate_scale_command(text):
    """Normalise and check a station command before either transport sends it."""
    command = ' '.join(str(text).split()).upper()
    head, _, argument = command.partition(' ')
    if head in ('INFO', 'TARE', 'CLEAR'):
        if argument:
            raise ValueError('Weight-station command takes no value')
    elif head == 'CAL':
        if not re.fullmatch(r'\d+(\.\d{1,3})?', argument):
            raise ValueError('Enter the known weight in kilograms')
    elif head == 'MOUNT':
        if not re.fullmatch(r'\d{1,5}', argument):
            raise ValueError('Enter the sensor to platform distance in millimetres')
    else:
        raise ValueError('Unknown weight-station command')
    return command


class ScaleLink:
    """Command channel to the Module 3 station over the live BLE connection.

    Only one command is in flight at a time, so a reply can never be delivered
    to the wrong request. Commands are validated before they reach the station.
    """
    TIMEOUT = 12

    def __init__(self):
        self.loop = None
        self.client = None
        self.pending = None
        self.gate = threading.Lock()

    def attach(self, loop, client):
        self.loop, self.client = loop, client

    def detach(self):
        self.loop = self.client = None

    def deliver(self, _characteristic, data):
        pending = self.pending
        if pending is not None and not pending.done():
            pending.set_result(bytes(data))

    async def send(self, command):
        pending = self.loop.create_future()
        self.pending = pending
        try:
            await self.client.write_gatt_char(SCALE_COMMAND, command.encode('ascii'), response=True)
            reply = json.loads((await asyncio.wait_for(pending, 6)).decode('utf8'))
        finally:
            self.pending = None
        if not isinstance(reply, dict) or 'ok' not in reply:
            raise ValueError('Weight station sent an invalid reply')
        return reply

    def command(self, text):
        command = validate_scale_command(text)
        with self.gate:
            loop, client = self.loop, self.client
            if loop is None or client is None or not client.is_connected:
                raise ValueError('Weight station is not connected')
            future = asyncio.run_coroutine_threadsafe(self.send(command), loop)
            try:
                return future.result(self.TIMEOUT)
            except FutureTimeout as exc:
                future.cancel()
                raise ValueError('Weight station did not reply') from exc


class ScaleWifi:
    """Line-oriented TCP link to the station's Wi-Fi transport.

    The station joins Module 1's access point, mirrors the serial telemetry as
    `key=value` lines and answers commands with the same JSON document as the
    BLE result characteristic. One station protocol, two transports.
    """

    TIMEOUT = 12
    FRESH = 3.0
    # The station publishes about two telemetry lines per second. A read
    # timeout lets a half-open link after an ESP32 reset release the accept
    # loop instead of blocking forever and leaving reconnects in the backlog.
    CLIENT_TIMEOUT = 6.0

    def __init__(self):
        self.client = None
        self.since = 0.0
        self.at = 0.0
        self.port = None
        self.ready = threading.Event()
        self.replies = queue.Queue(maxsize=4)
        self.gate = threading.Lock()
        self.stop = threading.Event()

    @property
    def online(self):
        return self.client is not None and time.monotonic() - self.at <= self.FRESH

    def serve(self, bind, port, on_line, on_close):
        self.stop.clear()
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((bind, int(port)))
            server.listen(1)
            server.settimeout(1)
            self.port = server.getsockname()[1]
            self.ready.set()
            while not self.stop.is_set():
                try:
                    client, _ = server.accept()
                except TimeoutError:
                    continue
                with client:
                    client.settimeout(self.CLIENT_TIMEOUT)
                    client.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
                    self.client = client
                    self.since = self.at = time.monotonic()
                    self.replies = queue.Queue(maxsize=4)
                    logging.info('Weight station joined over Wi-Fi')
                    try:
                        with client.makefile('rb') as stream:
                            for raw in stream:
                                self.at = time.monotonic()
                                text = raw.decode('ascii', 'replace').strip()
                                if not text:
                                    continue
                                if text.startswith('{'):
                                    try:
                                        reply = json.loads(text)
                                    except ValueError:
                                        continue
                                    try:
                                        self.replies.put_nowait(reply)
                                    except queue.Full:
                                        pass
                                else:
                                    on_line(text)
                    except OSError:
                        pass
                    finally:
                        self.client = None
                        on_close()

    def command(self, text):
        command = validate_scale_command(text)
        with self.gate:
            client = self.client
            if client is None or not self.online:
                raise ValueError('Weight station is not connected')
            while not self.replies.empty():
                self.replies.get_nowait()
            try:
                client.sendall((command + '\n').encode('ascii'))
            except OSError as exc:
                raise ValueError('Weight station is not connected') from exc
            try:
                reply = self.replies.get(timeout=self.TIMEOUT)
            except queue.Empty:
                raise ValueError('Weight station did not reply') from None
        if not isinstance(reply, dict) or 'ok' not in reply:
            raise ValueError('Weight station sent an invalid reply')
        return reply


class NanoFrames:
    def __init__(self):
        self.buf = bytearray()
        self.sequence = None

    def feed(self, data):
        self.buf.extend(data)
        while len(self.buf) >= 3:
            a, b, c = self.buf[:3]
            if a & 0xc0 != 0x80 or b & 0x80 or c & 0xe0:
                del self.buf[0]
                continue
            del self.buf[:3]
            seq = a & 63
            if self.sequence == seq:
                continue
            lost = 0 if self.sequence is None else (seq-self.sequence-1) & 63
            self.sequence = seq
            yield ((b & 31) << 5) | c, bool(b & 0x60), lost


def gps_fix(line):
    """RMC sentences include the GNSS UTC time, validity and coordinates."""
    if not line.startswith('$') or '*' not in line:
        return None
    body, checksum = line[1:].rstrip().split('*', 1)
    check = 0
    for c in body.encode('ascii'):
        check ^= c
    if not re.fullmatch(r'[0-9a-fA-F]{2}', checksum) or int(checksum, 16) != check:
        return None
    fields = body.split(',')
    if fields[0] not in ('GPRMC', 'GNRMC') or len(fields) < 10:
        return None
    if fields[2] != 'A':
        return dict(status='no_fix', latitude=None, longitude=None)
    def coordinate(raw, sign, digits, hemispheres, limit):
        if sign not in tuple(hemispheres) or not re.fullmatch(r'\d{'+str(digits+2)+r'}(\.\d+)?', raw):
            raise ValueError('Invalid NMEA coordinate')
        minutes = float(raw[digits:])
        value = int(raw[:digits])+minutes/60
        if minutes >= 60 or value > limit:
            raise ValueError('NMEA coordinate out of range')
        return round(-value if sign == hemispheres[1] else value, 7)
    return dict(status='fix', latitude=coordinate(fields[3], fields[4], 2, 'NS', 90),
                longitude=coordinate(fields[5], fields[6], 3, 'EW', 180),
                nmea_utc=fields[1], nmea_date=fields[9])


class Acquisition:
    # The MAX30102 worker and the ECG filters are shared with the deployed Module 1.
    pulse_worker = sensor.SensorMonitor.pulse_worker

    def __init__(self, cfg):
        self.cfg = cfg
        self.lock = threading.RLock()
        self.stop = threading.Event()
        self.pulse_trace = deque(maxlen=250)
        self.ecg_trace = deque(maxlen=1100)
        self.states = {}
        self.scale = ScaleStream()
        self.scale_link = ScaleLink()
        self.scale_wifi = ScaleWifi()
        self.station_wifi = ScaleStream()
        self.ecg_enabled = True
        self.gaps = 0
        self.workers = []

    def publish(self, name, status, **values):
        with self.lock:
            self.states[name] = (time.monotonic(), utc_now(), status, values)
            if name == 'ecg' and not values:
                self.ecg_trace.clear()

    def start(self):
        # The Module 3 station is Wi-Fi only since 12 December 2026: its BLE
        # service was removed, so there is nothing to scan for. The station's
        # TCP worker serves both telemetry and commands.
        for name, fn in [('pulse', self.pulse_worker), ('ecg', self.nano), ('gps', self.gps),
                         ('battery', self.battery), ('pressure', self.pressure),
                         ('scale_wifi', self.station_net)]:
            worker = threading.Thread(target=self.supervise, args=(name, fn), name=name, daemon=True)
            self.workers.append(worker)
            worker.start()

    def supervise(self, name, fn):
        while not self.stop.is_set():
            try:
                fn()
            except Exception as exc:
                self.publish(name, 'Unavailable: '+str(exc)[:120])
            self.stop.wait(3)

    def begin(self):
        with self.lock:
            self.pulse_trace.clear()
            self.ecg_trace.clear()
            self.scale.reset()
            self.station_wifi.reset()
            self.gaps = 0
            return time.monotonic()

    def station_values(self, now, start):
        """Prefer the Wi-Fi station link; BLE stays the fallback transport."""
        if self.scale_wifi.online:
            return self.station_wifi.snapshot(now, start)
        return self.scale.snapshot(now, start)

    def snapshot(self, start, traces=True):
        now = time.monotonic()
        def state(name, wait=0):
            updated, captured, status, values = self.states.get(name, (0, None, 'Waiting for '+name, {}))
            age = max(0, now-updated)
            if updated < start or now-start < wait or age > 3:
                if values:
                    status = 'Waiting for fresh '+name
                values = {}
            return dict(age_seconds=round(age, 3), captured_at=captured if updated >= start else None,
                        status=status, values=dict(values))
        with self.lock:
            groups = {n:state(n, 8.5) for n in ('pulse', 'ecg')}
            for n in ('bmp', 'dht', 'mlx'):
                groups[n] = dict(age_seconds=0, status='On tab' if n == 'mlx' else 'Not fitted', values={})
            extras = {n:state(n) for n in ('gps', 'battery', 'pressure')}
            extras['ecg_missing_frames'] = self.gaps
            snap = dict(timestamp=utc_now(), sensors=groups, ecg_enabled=True, module1=extras,
                        module3=self.station_values(now, start))
            for n in ('pulse', 'ecg'):
                snap[n+'_trace'] = [(t, v) for t, v in getattr(self, n+'_trace') if t >= start] if traces else []
            return snap

    def nano(self):
        import serial
        frames = NanoFrames()
        recent = deque(maxlen=250)
        last_estimate = last_publish = last_time = 0.
        estimate = {}
        with serial.Serial(self.cfg['ecg_port'], 9600, timeout=.15, exclusive=True) as port:
            port.reset_input_buffer()
            while not self.stop.is_set():
                batch = list(frames.feed(port.read(3)))
                end = time.monotonic()
                if end - last_time > .15:
                    recent.clear()
                    estimate = {}
                    self.publish('ecg', 'Waiting for Nano UART')
                for raw, off, lost in batch:
                    if lost or off:
                        recent.clear()
                        estimate = {}
                        with self.lock:
                            self.gaps += lost
                            self.ecg_trace.clear()
                    last_time = end
                    if off:
                        self.publish('ecg', 'Electrode off')
                        continue
                    volts = raw * self.cfg['ecg_vref'] / 1023
                    recent.append(volts)
                    with self.lock:
                        self.ecg_trace.append((end, volts))
                        trace = list(self.ecg_trace)
                    if end-last_estimate >= 1:
                        estimate = sensor.estimate_ecg(trace)
                        last_estimate = end
                    if end-last_publish >= .2:
                        quality = sensor.ecg_signal_status(recent)
                        good = quality.startswith('ECG input active')
                        self.publish('ecg', estimate.get('status', quality) if good else quality,
                                     voltage_v=round(volts, 4), heart_rate_bpm=estimate.get('heart_rate_bpm') if good else None,
                                     candidate_bpm=estimate.get('candidate_bpm') if good else None,
                                     quality_percent=estimate.get('quality_percent', 0) if good else 0)
                        last_publish = end

    def gps(self):
        import serial
        with serial.Serial(self.cfg['gps_port'], 9600, timeout=1, exclusive=True) as port:
            while not self.stop.is_set():
                try:
                    fix = gps_fix(port.read_until(b'\n', 120).decode('ascii'))
                except (UnicodeError, ValueError):
                    continue
                if fix:
                    self.publish('gps', fix.pop('status'), **fix)

    def battery(self):
        if not self.cfg['battery_divider_enabled']:
            self.publish('battery', 'Divider awaiting bench verification')
            self.stop.wait()
            return
        with sensor.smbus2.SMBus(1) as bus:
            while not self.stop.is_set():
                junction = sensor.read_ecg_adc(bus, 0)
                self.publish('battery', 'Uncalibrated divider', adc_v=junction, pack_v=round(junction*83/15, 3))
                self.stop.wait(1)

    def pressure(self):
        if not self.cfg['pressure_input_enabled']:
            self.publish('pressure', 'HX710B awaiting bench verification')
            self.stop.wait()
            return
        import lgpio
        data_gpio = int(self.cfg.get('pressure_input_gpio', 27))
        clock_gpio = int(self.cfg.get('pressure_clock_gpio', 6))
        chip = lgpio.gpiochip_open(self.cfg['gpio_chip'])
        try:
            lgpio.gpio_claim_input(chip, data_gpio)
            lgpio.gpio_claim_output(chip, clock_gpio, 0)
            while not self.stop.wait(.02):
                if lgpio.gpio_read(chip, data_gpio):
                    continue
                bits = 0
                for index in range(25):  # 24 data bits, then select differential input for next conversion
                    t = time.perf_counter_ns()
                    lgpio.gpio_write(chip, clock_gpio, 1)
                    try:
                        if index < 24:
                            bits = (bits << 1) | lgpio.gpio_read(chip, data_gpio)
                    finally:
                        lgpio.gpio_write(chip, clock_gpio, 0)
                    if time.perf_counter_ns()-t > 60000:
                        raise ValueError('HX710B clock overrun')
                if bits in (0, 0x7fffff, 0x800000, 0xffffff):
                    self.publish('pressure', 'Invalid or saturated raw signal')
                else:
                    self.publish('pressure', 'Raw bench counts only', raw=bits-(1 << 24) if bits & 0x800000 else bits)
        finally:
            lgpio.gpiochip_close(chip)

    def ble(self):
        asyncio.run(self.scale_loop())

    def station_net(self):
        """Serve the station's Wi-Fi transport, one link at a time."""
        self.scale_wifi.serve(
            self.cfg.get('station_bind', '0.0.0.0'),
            self.cfg.get('station_port', 8890),
            self.station_line,
            self.station_closed,
        )

    def station_line(self, text):
        try:
            with self.lock:
                self.station_wifi.feed_line(text, time.monotonic(), utc_now())
        except ValueError:
            logging.info('Weight station sent an invalid line')

    def station_closed(self):
        with self.lock:
            self.station_wifi.reset()
        logging.info('Weight station Wi-Fi link closed')

    def scale_command(self, text):
        """Send a calibration or tare command to the Module 3 station."""
        if self.scale_wifi.online:
            return self.scale_wifi.command(text)
        return self.scale_link.command(text)

    def station_status(self):
        """Station calibration state, independent of any monitoring session."""
        link = self.scale_link
        online = self.scale_wifi.online or bool(
            link.client is not None and link.client.is_connected
        )
        with self.lock:
            station = self.station_values(time.monotonic(), 0)
        return dict(online=online, weight=station.get('weight'), height=station.get('height'))

    async def scale_loop(self):
        from bleak import BleakClient, BleakScanner
        from bleak.exc import BleakError
        def packet(_char, data):
            with self.lock:
                try:
                    self.scale.feed(data, time.monotonic(), utc_now())
                except ValueError:
                    self.scale.reset()
        while not self.stop.is_set():
            try:
                address = self.cfg['scale_address'].upper()
                device = await BleakScanner.find_device_by_filter(
                    lambda d, ad: d.address.upper() == address and
                    (ad.local_name == 'IMM-SCALE' or SCALE_SERVICE in ad.service_uuids), timeout=5)
                if device:
                    # BlueZ aborts individual LE connection attempts at marginal
                    # range; bleak retries internally, so give it a long window.
                    async with BleakClient(device, timeout=20) as client:
                        service = client.services.get_service(SCALE_SERVICE)
                        if not service or not service.get_characteristic(SCALE_MEASUREMENT):
                            raise ValueError('Scale service mismatch')
                        await client.start_notify(SCALE_MEASUREMENT, packet)
                        if service.get_characteristic(SCALE_COMMAND):
                            await client.start_notify(SCALE_RESULT, self.scale_link.deliver)
                            self.scale_link.attach(asyncio.get_running_loop(), client)
                            logging.info('Weight station connected')
                        while client.is_connected and not self.stop.is_set():
                            await asyncio.sleep(.4)
            # A dropped link surfaces as a D-Bus EOF or a backend-specific
            # exception, so the acquisition loop must survive any failure here
            # instead of losing the station until the next service restart.
            except Exception as exc:
                logging.info('Weight station unavailable: %s', exc)
            finally:
                if self.scale_link.client is not None:
                    logging.info('Weight station disconnected')
                self.scale_link.detach()
                with self.lock:
                    self.scale.reset()
            await asyncio.sleep(2)

