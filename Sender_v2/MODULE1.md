# Module 1 headless sender

The Pi 5 runs [module1.py](module1.py) from its existing sender directory and Python environment. One system service owns acquisition, the Module 2 request handlers, the Module 3 BLE subscription and the Zigbee outbox. The AP service manages the Linux network interface separately. The v2 desktop launcher is disabled. Existing SQLite patients, ID counters, drafts and released submissions continue in the same database.

## Direct connections

| Peer | Connection | Data |
|---|---|---|
| Module 2 Zero 2 W | Join the Pi's WPA2 SSID `Immortals-Module1`. DHCP gives the tab an address. Connect to `10.73.1.1:8741` using TLS. | Display updates, operator actions, surface temperature, notes, image originals and microphone chunks in both request/response directions. |
| Module 2 Bluetooth | Pair the tab with the Pi using BlueZ, then connect to its fixed Classic RFCOMM channel 7. Wrap that socket in the same TLS protocol. | Patient controls, small readings, notes, receipts and display status. Wi-Fi carries the waveform arrays and original media. |
| Module 3 ESP32 | The Pi scans as a BLE central and subscribes to the 20-byte calibrated characteristic of the configured station. | Weight, height, quality, sequence and independent sensor ticks. The address in [module1_config.json](module1_config.json) follows the ESP32's recorded base MAC and the classic ESP32 Bluetooth offset. Confirm it against the actual advertisement at commissioning. [Station packet](../Module3_Scale/README.md) |
| Development laptop | The Pi also joins the saved laptop hotspot on `wlan0`. SSH as `pi` at its DHCP address. | SSH debugging and source synchronization. The tab AP works locally when the development hotspot is absent. |

The Zero 2 W requires 2.4 GHz. The Pi 5 firmware supports one simultaneous station and AP on a common channel. The AP helper follows the station frequency, with channel 1 as its standalone default. The tab subnet has DHCP with no advertised default route or DNS server. Both module connections work without an external router. Configure the tab with the AP password, the private application token and the Pi's public TLS certificate using a trusted provisioning link. The Pi stores these as `ap.psk`, `tab.token` and `tab.crt` under `~/.config/amar-module1/`; keep `tab.key` on the Pi. Connect with certificate verification and server name `10.73.1.1` or `module1`. Limit BlueZ discoverability to tab pairing.

## Tab protocol

Each TLS connection serves one newline-terminated UTF-8 JSON request, maximum 16 KiB, with `op` and `token`. Responses are one JSON line containing `ok` and `result` or `error`. A mutating request also supplies a canonical UUID in `id`. Retry the same request with the same ID over either link. The persisted result prevents duplicate registration, capture or release. A changed payload under that ID is rejected. Use timezone-aware ISO 8601 times. The tab retains its unsent captures until the Pi acknowledges their durable commit.

| Operation | Request and response |
|---|---|
| `patients`, `register` | Search by optional `search` and `offset` in pages of ten. Register with `name`, integer `age` and v2 `sex`. The Pi returns the patient profile. |
| `open`, `close` | Open with `patient_id`. The Pi returns `session_id`, `started_at` and patient identity. Closing or replacing a session retains its time bounds. Close, capture, record, again and history requests carry both `patient_id` and `session_id`. |
| `live` | Poll while the display is open. Includes session, link and gateway status. With a patient selected, the reply includes sensor states, units, waveforms over Wi-Fi, Module 1 and scale data, recent tab events and the current recording ID. |
| `capture` | Supply the original `captured_at`, `kind` and a `data` object including `quality`. Kinds are `temperature` (numeric or null `object_c`, optionally `ambient_c`), `note` or `input` (bounded `text`), `image` and `audio`. Send detached captures against their original known session. The Pi checks capture times against that session, including after a patient switch. |
| `record`, `again` | Capture a fixed, explicitly partial reading when some sensors are unavailable. Automatic capture requires three stable seconds of qualified optical/ECG, fresh surface temperature labelled `ready` or `good`, and calibrated scale values. Again restarts that session's check and discards its last snapshot only while it is a draft. |
| `history`, `saved`, `read`, `download` | Page session captures or the saved-record list with `offset`. Read a fixed record by `submission_id`. Wi-Fi download returns a JSON line with size and SHA-256 followed by that many original bytes. |
| `history_remote` | Return the patient's latest projected cloud history entry. The device keeps only the newest cloud capture per patient, so this list has one item rather than the whole history. |
| `edit_patient` | Update the tab-facing directory and live patient display by ID. The command carries name, age, sex and optional phone. Omitting the phone clears it. The reply includes a monotonic profile revision. Gateway submissions retain the original registration identity. |
| `discard` | Remove an unreleased encounter by patient and session ID, including unsent originals. The Pi remembers the discarded session ID across restarts and rejects delayed opens and captures. A visit with previously released data closes into history. |
| `send`, `sync`, `receipt` | Send releases one `submission_id`. Sync releases all saved drafts and retries rejected submissions. Receipt returns the record state and a separate `media_gateway` state for originals. Recording alone keeps a local draft. |

For example, a tab temperature event uses the following structure. Substitute actual identifiers, time, token and reading.

```json
{"op":"capture","token":"<paired token>","id":"<event UUID>","patient_id":"<selected patient>","session_id":"<session UUID>","captured_at":"2026-12-10T12:30:00+00:00","kind":"temperature","data":{"object_c":null,"ambient_c":null,"quality":"sensor unavailable"}}
```

**Images and audio.** Put the byte count in `data.size` and the lowercase SHA-256 in `data.sha256`. Include the content type. For microphone streaming, send bounded chunks with a shared `stream_id` UUID, distinct event UUIDs, consecutive zero-based `chunk_index`, original start times, audio format and any gap metadata. The Pi preserves the supplied metadata and rejects a repeated stream position with a different identity. Wait for the `{"ready":true,"size":...}` line, send exactly that many raw bytes, then wait for the final `ok`. The Pi serializes original uploads, limits each to 16 MiB and keeps a 512 MiB spool. Space and checksum failures leave the tab responsible for retry. Status and acquisition continue during upload.

**Gateway delivery.** Patient-linked vitals, scale readings, tab events and media manifests use the existing v3 Zigbee protocol. Up to 4 KiB of original media is included in its record as base64. Larger originals remain queued for authenticated SFTP to the separate gateway. The original file name links its event UUID and SHA-256 to the Zigbee manifest. The bulk worker requests an fsync, renames the file and checks a downloaded copy before reporting `saved_by_gateway`. A gateway or cloud receipt for metadata does not complete delivery of a large original. The uploader keeps the Pi copy for recovery.

Bulk commissioning requires a reachable SFTP account on the gateway with a writable home. The gateway can join the Pi-hosted network. Authorize the Pi's `media_ed25519.pub` for a restricted SFTP user, provision the verified gateway host-key line as `~/.config/immortals-module1/gateway_known_hosts`, and match `gateway_sftp` to that account. This Module 1 deployment supplies the sender side. The [receiver](../Receiver_v2/README.md) independently uploads image originals to Firebase Storage after their manifest reaches Firestore. Set its image inbox to the SFTP account's finalized originals directory. Verify physical enrollment and end-to-end transfer when commissioning the devices. No Firebase credentials belong on the sender.

As provisioned on 15 December 2026: Module 0 runs the restricted account `immortals-media`, its home is `/home/immortals-media`, the finalized originals directory is `/home/immortals-media/originals` (mode 2770, group `immortals-media`, which the gateway service user `module0` belongs to), and `gateway_sftp` is `immortals-media@module0.local`. The account's shell is `/bin/bash` because sshd executes a forced `command=` through the login shell; `authorized_keys` restricts it to `/usr/lib/openssh/sftp-server`. A 20 kB upload and download through `Media.send_original` and `Media.fetch_original` matched by SHA-256. The camera capture that would produce a real image is still a field check.

## Wiring and operation

The MAX30102 supplies optical heart rate and estimated SpO₂. The isolated Nano UART supplies ECG, lead-off and a six-bit frame sequence. Duplicates are dropped, loss clears the waveform segment, and the qualified and candidate ECG rates remain separate. Set `ecg_vref` from the measured Nano reference. GPS uses checksummed NMEA RMC on UART0. The HX710B reader is for raw pressure-bench counts. ADS1115 A0 is reserved for the protected battery divider. Both inputs default off pending verification of the new wiring. Module 1 does not operate the pump or valves. The infrared surface-temperature sensor is on the tab. [Current wiring](../docs/hardware/MODULE1_MAIN_WIRING.md)

Scale readings start unavailable. The first notification after connecting or selecting a patient establishes a baseline. An advancing device timestamp, ready status and fresh Pi observation are required per sensor. Both original 32-bit device times and Pi receipt times are retained. Calibration, identity checks and the ECG simulator precede physical acceptance.

```sh
systemctl status amar-module1 amar-module1-ap
journalctl -fu amar-module1
iw dev
nmcli device status
```

Runtime source is under `/home/pi/Desktop/AMAR_Monitor_v2`. Bleak 0.22.3 and its dependencies are installed in `~/.local/share/amar-module1/deps` for this service. The AP uses the system wpa_supplicant, iw, NetworkManager and dnsmasq. Its root-owned helper in `/usr/local/libexec` and units in `/etc/systemd/system` are installed copies. On subsequent source changes run `python Sender_v2/sync.py --push` from the laptop. Reinstall changed units or the AP helper before restarting their service. A verify-only invocation omits `--push`. Runtime databases, media, secrets and Python environments stay on the Pi.

### Clinical record extension — 10 December 2026

The tab's `register` command also accepts `mobile_number` as a 7–15 digit string, optionally beginning with `+`. The existing `capture` command accepts two additional text kinds. Both carry the original `captured_at`, selected patient/session IDs, a unique request ID and `data.quality`. Explicit partial recording and these detached captures work without waiting for the automatic all-sensor stability gate.

- `transcript` accepts `segments` with original text, integer `start_ms` and `end_ms` offsets, optional `speaker_id` and quality. Optional event fields include `language`, `transcription_model`, `diarization_model`, `model_version` and `ended_at`. Use separate event IDs for consecutive bounded batches that exceed the existing tab envelope limit.
- `care` accepts `category`, `text` and optional `recorded_by`, `model`, `model_version`, `language`, `review_status` and `source_refs`. The [record contract](../AMAR-Connect/docs/PATIENT_HISTORY.md) lists the supported decisions and Firestore paths.

The existing draft, explicit send, durable acknowledgement and retry path carries these events. The operator or offline processor supplies the text.

Registration accepts `created_by` for the patient creator. Opening a session accepts `operator` for its recording operator. It survives a restart and applies to automatic recordings. Manual `record` and `capture` accept a per-event `operator` override. Tab callers can also supply `operator_name`. An older caller can omit the field. The sender saves the attribution in the original immutable reading and history. It never infers an operator from the patient's creator. The existing Module 1 GPS sample in each vitals snapshot carries the fix, latitude, longitude, age and observation time for that capture.

For `capture` with `kind=image`, supply `data.image_kind` as `portrait`, `prescription`, `injury` or `image`, and an optional `caption`. The receiver validates the event ID, size and original SHA-256 before publishing JPEG, PNG or WebP. The tab protocol's 16 MiB original-file limit still applies. The dated source manifest still identifies the last synchronized Pi version.

For the integration bench, first confirm SSH and the direct tab network after cold boot with the laptop hotspot present and absent. Pair the real tab and scale, confirm wired input identities and electrical checks, and exercise reconnect during a patient switch, audio capture and gateway outage. Verify the original timestamps, checksums and each application's acknowledgement at both ends. The [development log](../docs/development/development.md) records this deployment, tests and rollback.

