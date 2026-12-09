# Module 2 — Raspberry Pi Zero 2 W touchscreen tab

The detachable tab carries the display, camera, two microphones and infrared surface-temperature sensor. Module 1 owns the patient record and runs inference. This is the proposed tab wiring. The separate Raspberry Pi 2 in stock was considered for an earlier bench trial.

## Signal wiring

| Device | Zero 2 W connection | Details |
|---|---|---|
| GY-906 and INA219 | Physical 1 (3V3), 9 (GND), 3 (GPIO2 SDA), 5 (GPIO3 SCL) | Expected I²C addresses 0x5A and 0x40. Verify board voltage and bus pull-ups. |
| Both INMP441 microphones | Physical 17 (3V3) and 39 (GND) | Physical 12 / GPIO18 to SCK, 35 / GPIO19 to WS, 38 / GPIO20 to SD. Set one L/R low and the other high. Verify two separate audio channels. |
| Camera | CSI | Fit the Zero-specific ribbon for the camera connector. Keep the fixed-focus 5 MP prototype choice distinct from the autofocus option. |
| Waveshare 7-inch display | Mini-HDMI video and USB touch | Provide a rated 5 V display supply and check the touch USB interface. |
| Aiming laser driver | Physical 16 / GPIO23 | Proposed 1 kΩ to NPN base, 10 kΩ pull-down, emitter to GND. Leave the emitter module disconnected until its rating and driver defaults are verified. |
| Dock-state input, proposed | Physical 22 / GPIO25 | Reserve this input until the dock source and interface are confirmed. The earlier 10 kΩ / 20 kΩ divider can reach 3.50 V at 5.25 V dock input. Qualify levels and Pi-off backfeed first. |

## Power and local links

For the bench, use rated 5 V supplies for the Pi and display. Detached operation needs a single-cell charger with a power path and a regulated 5 V output sized for the measured Pi, display, camera and peripheral peaks. The MT3608 is allocated to Module 3. The tab's battery regulator, dock interface and measured runtime are open. The proposed INA219 shunt sits in series with battery positive ahead of the power-path board. Check polarity, voltage drop, current rating and the protected return path.

Bluetooth is planned for control and small readings. Local Wi-Fi carries images and audio. Save captures with their original patient, session, event ID and time for retry after reconnect. Module 1 finalizes patient records. [Hardware and software interfaces](../architecture/HARDWARE_INTERFACES.md)

## Bring-up

On the target image, enable I²C and confirm both addresses with `i2cdetect -y 1`. Verify the I²S overlay on that image, check `arecord -l`, and record each microphone separately in a stereo capture. Verify the camera with `rpicam-hello` and exercise HDMI video and USB touch. Dock detection, charge-and-run, local links and the integrated tab application still require physical acceptance.
