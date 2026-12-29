# AMAR Dual-Connectivity Implementation Plan

**Document type:** Hardware + networking + software implementation specification for the AMAR engineering agent
**Version:** 1.1
**Prepared:** 16 December 2026
**Updated:** 29 December 2026
**Status:** Adopted target architecture. Zigbee support, persistent field-unit identity and automatic transport selection with the direct-IP fallback adapter are implemented locally; the GSM/LTE path is deferred and disabled by default until modem, SIM, WireGuard and Module 0 public reachability are provisioned.
**Scope:** Direct Module 1 ↔ Module 0 synchronisation over either Zigbee or GSM/LTE, with Module 0 remaining the only gateway to Firebase.

> **Owner decision and implementation status — 29 December 2026.** The owner adopted this document as AMAR's target connectivity architecture on 29 December 2026. The GSM/LTE modem is not available yet, so GSM/LTE is not used now: it remains designed in, disabled by configuration, and will be enabled later without redesign. The existing Zigbee link stays the active transport and Module 0 remains the only Firebase gateway.
>
> **Owner hardware update — 29 December 2026 (supersedes USB assumptions in the earlier chores).** Zigbee moved from USB/CP2102 carriers to Raspberry Pi 5 GPIO UARTs: Module 1 XBee PRO S2B on UART4 GPIO12/13 (`/dev/ttyAMA4`), Module 0 XBee on UART0 GPIO14/15 (`/dev/ttyAMA0`). The owner supplied a Robocraze/SIMCom A7670C 4G LTE module image and asked to reserve its pins for Module 1; UART2 GPIO4/5 (`/dev/ttyAMA2`) and GPIO23/20/21/19 are now reserved and unconnected for that modem, recorded in the disabled `gsm` section of `Module1_v2/module1_config.json`. The earlier preference for a USB LTE modem/HAT and the USB-specific power checklist below are historical planning input; the A7670C board does not exist yet and its true supply voltage/current and UART logic levels must be verified from its datasheet or measurements before it is wired. The module can work at UART/AT + PPP level if its breakout provides a regulated high-current supply and 3.3 V-safe UART levels; bare SIMCom UART is 1.8 V. Linux PPP/WireGuard provisioning and Module 0 public reachability remain **Not started / planned**. See [Module 0 gateway wiring](../hardware/MODULE0_GATEWAY_WIRING.md) and [Module 1 wiring](../hardware/MODULE1_MAIN_WIRING.md).
>
> **Implemented locally — Implemented but not fully verified:**
>
> - **Module 1 transport manager** (`Module1_v2/transport.py`): `ZigbeeTransport` (priority 1, enabled) and `DirectIpTransport` (priority 2, disabled by default) sit behind `TransportManager`. It selects connected transports in configured priority order, marks a failed transport unavailable with bounded exponential cooldown, falls back automatically on connection/send failure, and after two unacknowledged attempts for one event prefers the other enabled transport. Event identity (`request_id`) and the outbox entry never change across retries or transports, so gateway idempotency prevents duplicates. Responses enter the existing `PatientSender._received` path, and `status()['transport']` reports each link and the active choice.
> - **Prototype field-unit identity:** `Module1_v2/zigbee_config.json` sets `device_id: "AMAR-M1-PROTO-001"`. Module 1 persists it once in its local SQLite `sync_state` table (`Store.ensure_device_id`) so later config edits do not split one unit's history. The ID travels in v3 events (`device_id`), created patient profiles, readings, headless captures and Firestore patient/latest/session/reading records. Radio `sender_id` remains the transport address; existing records lacking `device_id` default additively to that radio address, and a reading's `device_id` must match its envelope.
> - **Module 0 direct-IP API** (`Module0_v2/gateway_api.py`): disabled by default (`receiver_config.json`). When enabled it binds the configured private/VPN address, requires a bearer token from a protected file (or test-supplied `token`), enforces `allowed_senders`, optional TLS and body limits, and exposes `GET /api/gateway/v1/health` and `POST /api/gateway/v1/message`. Requests run through the same `validate_event` → `PatientGateway.accept` → durable outbox → cloud-worker path as Zigbee, with synchronously returned application responses; the Zigbee response queue is unchanged. Status appears under `gateway_api` in `/api/readings`.
> - **Local verification (WSL Ubuntu, synthetic data only):** Module 1 tests passed 85 tests with 3 platform skips; Module 0 tests passed 27 tests, including `test_dual_connectivity.py` and `test_gateway_api.py` (auth, disabled default, sender/identity rejection, duplicate `request_id` idempotency, device-ID persistence).
>
> **Deferred or not started:** Phase 1 Module 0 public reachability, Phase 2 LTE modem/SIM/power/EMI bench proof, Phase 3 WireGuard tunnel provisioning, Phase 6 large-media transfer over the tunnel and Phase 7 Pi/field acceptance. No Pi sync, hardware test, public-network test or cloud change was performed on 29 December 2026. Until those are completed, status is **Implemented but not fully verified** for the software path and **Not started / planned** for GSM/LTE hardware and networking.
>
> | Phase | Status on 29 December 2026 |
> |---|---|
> | Phase 0 — Repository/device reconnaissance | Repository inspection done; live Pi/network discovery not repeated |
> | Phase 1 — Direct Module 0 internet reachability | Not started / planned |
> | Phase 2 — LTE hardware proof of concept | Not started / planned (modem/SIM unavailable) |
> | Phase 3 — Direct WireGuard tunnel | Not started / planned |
> | Phase 4 — Gateway API and common acceptance path | Implemented but not fully verified (local tests) |
> | Phase 5 — Transport manager in Module 1 | Implemented but not fully verified (local tests) |
> | Phase 6 — Large media and two-way behaviour over direct IP | Not started / planned |
> | Phase 7 — Field acceptance and release | Not started / planned |

---

## 1. Mission and non-negotiable architecture

AMAR is a portable health-screening system made up of:

- **Module 0 — Raspberry Pi 5 gateway:** a separate Raspberry Pi 5 connected to the internet by Ethernet. It is the sole device-side gateway to Firebase/Cloud Firestore and the AMAR Connect cloud path.
- **Module 1 — Raspberry Pi 5 main field unit:** the main controller inside the portable field case. It owns the active patient/session context, aggregates sensors and local processing, keeps local records/outboxes, and communicates with Module 0.
- **Module 2 — Raspberry Pi Zero 2 W touchscreen tab:** operator UI, camera, microphones and supported local capture peripherals. It communicates locally with Module 1.
- **Module 3 — ESP32 weight/height station:** weight/height sensors; communicates with Module 1 over BLE as configured.

The requested change is to add **two alternative direct communication paths between Module 1 and Module 0**:

1. **Zigbee:** the existing local radio path.
2. **GSM/LTE mobile data:** a new IP path from Module 1 directly to Module 0.

Both paths must reach the **same gateway service and the same validation, persistence, deduplication and cloud-sync code** on Module 0.

### Hard requirements

1. **No application relay or cloud middleman between Module 1 and Module 0.** The GSM/LTE path must terminate at Module 0 itself. Do not introduce a third server, relay VM, hosted message broker, proxy service, or other external component to forward Module 1 traffic to Module 0.
2. **Module 0 is the only gateway between AMAR field units and Firebase.** Module 1 must not contain Firebase service-account credentials or write directly to Firebase.
3. **One data model and one synchronisation contract.** Switching transport must not create duplicate patients, visits, measurements, transcripts or media.
4. **Offline first.** Module 1 must continue capture and local saving if Zigbee and LTE are both unavailable.
5. **Bidirectional synchronisation.** Device records travel to Module 0; patient directory/profile updates, tombstones/deletions, history and acknowledgements can return from Module 0 to Module 1, using the currently supported data contract.
6. **No fabricated connectivity state.** Distinguish cellular registration, mobile IP connectivity, VPN handshake, application health, Zigbee reachability, gateway acceptance and cloud upload.
7. **No unsafe wiring assumptions.** Identify the exact modem carrier board, battery, protection/BMS, converters, and current ratings before finalising a circuit or BOM.

## 2. Feasibility and the single critical dependency

**The architecture is achievable without an application-level middleman**, provided Module 0 is reachable directly from the public internet on an explicitly configured endpoint.

Module 0's Ethernet connection gives it a path to the internet, but Ethernet alone does **not** prove that unsolicited connections from the internet can reach the Pi. Module 0 may be connected behind a router, firewall, institutional network or carrier-grade NAT (CGNAT).

For a direct LTE connection, select one of these viable Module 0 network arrangements:

- **Preferred:** Module 0 has a public, routable IPv4 address, or the upstream router has one and forwards a dedicated UDP port to Module 0.
- **Alternative:** Module 0 has globally reachable IPv6 and the network/firewall permits the configured WireGuard UDP traffic.
- **Dynamic public address:** use a hostname updated by dynamic DNS, with the same direct port-forward/firewall arrangements. Dynamic DNS is name resolution, not a relay.

If the Module 0 site is behind CGNAT or a firewall that cannot permit inbound traffic, a direct inbound VPN endpoint will not work until the network provider/admin supplies a public-reachability option. Do not silently replace this requirement with a cloud relay: report the blocker and request a network decision.

### Important NAT distinction

Module 1's mobile carrier may put its LTE connection behind CGNAT. **That is normally acceptable for this design** because Module 1 initiates an outbound WireGuard connection to Module 0's public endpoint. No public IP, port forwarding, or fixed IP is normally required on the Module 1 SIM.

Module 0 must be reachable. The field unit's SIM only needs an allowed outbound data path to that endpoint. Unless the operator requires a private enterprise APN, select an ordinary internet-capable APN/data plan for the prototype.

## 3. Target architecture

```mermaid
flowchart TB
    subgraph Field[AMAR field unit — one complete device]
      M2[Module 2 — touchscreen, camera, microphones]
      M3[Module 3 — ESP32 weight/height station]
      M1[Module 1 — Raspberry Pi 5\nPatient/session owner, local DB, persistent outbox]
      M2 <--> |Local Wi-Fi / Bluetooth as configured| M1
      M3 <--> |BLE| M1
      Z1[Module 1 XBee / Zigbee radio]
      LTE[4G LTE modem + SIM]
      M1 <--> Z1
      M1 <--> LTE
    end

    subgraph Reachability[Two direct transports to the SAME gateway]
      ZLINK[Zigbee radio link]
      WGLINK[Mobile operator data + encrypted WireGuard tunnel\nNo third relay]
    end
    Z1 <--> ZLINK
    LTE <--> WGLINK

    subgraph Gateway[Module 0 — Raspberry Pi 5, Ethernet internet]
      Z0[Existing Zigbee gateway interface]
      WG[WireGuard endpoint on Module 0]
      API[Authenticated gateway IP/API interface\nBound/restricted to VPN interface]
      STORE[Existing gateway validation + durable inbox/outbox\nIdempotent record handling]
      CLOUD[Existing cloud sync worker]
      Z0 <--> STORE
      WG <--> API
      API <--> STORE
      STORE <--> CLOUD
    end
    ZLINK <--> Z0
    WGLINK <--> WG
    CLOUD <--> FIREBASE[Firebase / Cloud Firestore]
    FIREBASE <--> SITE[AMAR Connect]
```

The LTE packets travel through the mobile operator's network and ordinary IP routing to Module 0. WireGuard encrypts that path. There is no separate forwarding application/server between the two Pis. The Ethernet router at the Module 0 site may provide NAT/port forwarding, but it is not an application middleman.

## 4. Recommended network approach

### 4.1 Use WireGuard for the direct LTE path

Run WireGuard on both Raspberry Pis:

- **Module 0:** WireGuard endpoint/server on the gateway Pi. It receives an inbound UDP tunnel connection through the Ethernet-side router/firewall.
- **Module 1:** WireGuard peer/client. It initiates the tunnel over the LTE modem's IP connection.

Use WireGuard as a private routed link between the devices. Restrict the route so Module 1 reaches only Module 0's VPN address and required gateway services; do not force all Module 1 internet traffic through Module 0.

WireGuard reference: https://www.wireguard.com/quickstart/

### 4.2 Example address plan (proposed; check for conflicts first)

These are examples, not assumed live addresses. Check home/camp LANs, Docker ranges, existing WireGuard interfaces and software configuration before choosing the final subnet.

| Item | Proposed example | Purpose |
|---|---|---|
| WireGuard subnet | `10.88.0.0/24` | Private tunnel network, if unused |
| Module 0 `wg0` | `10.88.0.1/24` | Gateway tunnel address |
| Module 1 `wg0` | `10.88.0.2/32` | One field-unit tunnel identity |
| WireGuard UDP port | `51820/UDP` | Example only; configure consistently |
| Gateway API | `https://10.88.0.1:<chosen-port>` | Private gateway endpoint over VPN |
| Bulk media/SFTP | `10.88.0.1:22` or current configured port | Only if the existing SFTP design is confirmed and hardened |

Each deployed Module 1 should have its own WireGuard peer key and unique tunnel address. Do not clone the same private key across field units.

### 4.3 Module 0 network commissioning

Before building the LTE circuit, the agent/operator must establish:

1. The actual Ethernet interface and LAN address of Module 0.
2. The upstream router's WAN address and whether it is public/routable.
3. Whether the site administrator permits inbound UDP on the selected WireGuard port.
4. Whether the router can reserve Module 0's LAN address and forward that UDP port to it.
5. Whether the external endpoint is static or dynamic. If dynamic, select a reputable dynamic DNS method that only updates DNS; it must not relay traffic.
6. If using IPv6, confirm Module 1's carrier/APN supports IPv6 reachability to the chosen endpoint and that the gateway firewall allows it.

A simple comparison of the router's WAN address with an external observed IP can flag likely CGNAT/double-NAT, but must be interpreted with the network administrator; it is not a substitute for verifying inbound reachability.

**Never expose the gateway's entire LAN, SSH, database or general administration interface to the public internet.** Only the WireGuard UDP endpoint should be exposed. Gateway application and SFTP services should be reachable through the tunnel only, with separate application authentication and host-key/certificate validation.

### 4.4 Proposed WireGuard configuration shape

The agent must generate actual keys locally on each Pi and install them with restrictive file permissions. The following snippets show the structure only. Do not put real keys in source control or this document.

**Module 0 — illustrative `/etc/wireguard/wg0.conf`:**

```ini
[Interface]
Address = 10.88.0.1/24
ListenPort = 51820
PrivateKey = <MODULE0_PRIVATE_KEY>

[Peer]
# One unique peer for Module 1
PublicKey = <MODULE1_PUBLIC_KEY>
AllowedIPs = 10.88.0.2/32
```

**Module 1 — illustrative `/etc/wireguard/wg0.conf`:**

```ini
[Interface]
Address = 10.88.0.2/32
PrivateKey = <MODULE1_PRIVATE_KEY>

[Peer]
PublicKey = <MODULE0_PUBLIC_KEY>
Endpoint = <PUBLIC_MODULE0_HOSTNAME_OR_IP>:51820
AllowedIPs = 10.88.0.1/32
PersistentKeepalive = 25
```

The `PersistentKeepalive = 25` setting is a starting point for keeping a NAT mapping alive when Module 1 is behind carrier NAT and must remain reachable through that mapping. Measure data use and reconnection behaviour on the actual carrier; remove or adjust keepalives if the design does not need them continuously.

Use the current distribution's WireGuard tooling and systemd integration. Verify routes and firewall behaviour before enabling it at boot. Do not overwrite an existing VPN configuration or existing firewall rules without a backup and rollback plan.

## 5. Cellular hardware and SIM requirements

### 5.1 Prototype hardware recommendation

For the proof of concept, prefer a **USB LTE modem or a supported LTE HAT/carrier that connects to Module 1 over USB**. USB-based networking is easier to test and replace than a bare cellular module soldered directly to a custom board.

Minimum selection criteria:

- LTE data in the actual deployment locations and supported frequency bands for the chosen Indian operator.
- Linux support and a documented interface (for example, a supported network interface or documented QMI/MBIM/PPP setup). Do not assume every modem exposes the same interface.
- Physical SIM slot and clear SIM-size documentation; use the correct SIM adapter/tray rather than forcing a SIM into the holder.
- Suitable LTE antenna connector(s), approved antenna(s), and a way to place the antenna outside or away from a metal enclosure where required.
- Published input-voltage range, peak/average current, thermal limits and startup behaviour for the exact carrier board.
- Recovery from loss of registration, packet-data session and network availability.

A SIM7600-family board can be evaluated as a candidate, not treated as an automatically approved part. SIMCom publishes materially different band sets for different variants. For example, the official product table lists different LTE-FDD/TDD bands for SIM7600E and other variants; verify the **exact SKU**, carrier bands and local coverage before buying: https://www.simcom.com/product/SIM7600.html

Do not choose a board only because its listing says “4G”. A board for another region may not support the operator's bands.

### 5.2 SIM/data plan

For the prototype, use a legitimately activated regular prepaid data SIM from a carrier with demonstrable coverage at the test locations. For multiple deployed devices, evaluate an IoT/M2M plan for lifecycle/usage management. Confirm:

- Data plan has sufficient allowance for metadata, transcripts, media and periodic health checks.
- The APN provides outbound public internet access to Module 0's public endpoint.
- Whether the carrier imposes firewalling, private-APN restrictions, VPN restrictions or usage caps.
- SIM PIN behaviour at unattended boot. Prefer a managed procedure that avoids an operator needing to type the PIN at every boot; do not put a PIN in source control.
- How data usage will be measured and surfaced in the device diagnostics.

Module 1 normally does **not** need a static/public IP because it initiates the tunnel to Module 0. A public/static address for the SIM is not a requirement for this architecture.

### 5.3 Power and electrical integration

**Do not finalise the circuit until the actual modem carrier board and existing Module 1 power assembly are identified and measured.** The supplied Module 1 wiring guide describes a battery-powered Pi 5, an XBee Zigbee carrier on USB, a provisional battery description and a Pi-rated supply path that still requires load qualification. Do not assume the current blue buck board or battery can supply the modem and Pi together safely.

Circuit planning requirements:

1. Read the battery pack label, actual series count/voltage, protection/BMS details and peak-current rating. The recorded “4S, 14.8 V, 5,200 mAh” description is provisional in the current hardware guide; verify the actual pack before using it in calculations.
2. Draw a separate modem power branch from the **protected, fused and switched** main battery distribution, unless the selected USB modem's documented power interface and the verified Pi USB budget support the complete load. Determine the DC/DC regulator based on the exact modem board input rating and measured peak demand.
3. Do not feed a modem directly from a GPIO pin, 3.3 V header or an unverified 5 V header. Do not parallel independent 5 V supplies through USB VBUS. Follow the exact carrier's power-path and USB backfeed recommendations.
4. Include branch protection, wire gauge and connectors rated for the actual current. Add bulk/low-ESR capacitance only according to the modem/carrier design guidance and verify regulator transient response by measurement; a capacitor is not a substitute for an undersized supply.
5. Check the Raspberry Pi 5 USB power budget. Raspberry Pi documentation lists up to 1.6 A for downstream USB peripherals with a 5 A supply and 600 mA with a 3 A supply; high-demand USB peripherals may need a suitable externally powered hub or dedicated supply. Reference: https://www.raspberrypi.com/documentation/computers/raspberry-pi.html
6. Preserve the existing XBee/CP2102 Zigbee connection and its USB port. Confirm that the modem, radio, camera/audio local links and any hub can coexist without USB brownout, port contention or thermal problems.
7. Verify common ground and data-interface arrangement exactly as required by the carrier board. If the modem is externally powered but uses USB data, prevent unintended VBUS back-feed.
8. Provide strain relief and mechanically secure the modem, SIM tray and antenna connectors. RF antenna(s) should be positioned to reduce interference and detuning from the XBee, Pi, battery, case metal and each other. Verify cellular and Zigbee performance with the actual enclosure closed.
9. Test under battery power and worst-case simultaneous workload—not only with the Pi wall adapter or a bench supply. Measure modem current, the 5 V rail, Pi undervoltage/reset events and enclosure temperature during LTE attach, data transmission and radio coexistence.

A bare SIM7600-class module may require a low-voltage supply with ampere-level current peaks. The exact requirements differ by module and carrier; use the selected module's hardware design and carrier-board schematic, not a generic online pinout. For reference, the SIMCom SIM7600 hardware documentation discusses burst-current and supply-voltage requirements: https://simcom.ee/documents/SIM7600E/sim7600g_sim7600g-h_hardware_design_v1.00.pdf

### 5.4 Circuit deliverables required from the agent

Before ordering or soldering, produce:

- An updated Module 1 block diagram and power tree.
- A specific modem/carrier-board choice and reasoned band/coverage check.
- A circuit schematic for battery input, branch fuse, DC/DC stage, modem supply, USB data and any required power isolation/backfeed protection.
- A pin/connector table based on the exact chosen board, not generic SIM7600 pin assumptions.
- A load budget covering Pi 5, XBee, sensors, actuators and LTE at idle, attach, upload and peak/transient states.
- A revised BOM with part numbers, ratings and unresolved assumptions clearly marked.
- A bench bring-up procedure with current-limited supply, polarity checks and measured acceptance values.

Do not invent fixed fuse/regulator ratings before the pack, modem carrier and current profiles are known.

## 6. Software architecture

### 6.1 Preserve the existing codebase and gateway

Before coding, inspect the current implementations and their README/validation records:

- `Module1_v2/` — Module 1 source and protocol.
- `Module0_v2/` — Module 0 gateway source and protocol.
- `Module2_Tab/` — Module 2 local UI and links.
- `Module3_Scale/` — Module 3 firmware and BLE contract.
- `docs/hardware/MODULE1_MAIN_WIRING.md` and `docs/hardware/README.md` — current hardware assumptions.
- `docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md` and `docs/planning/IMPLEMENTATION_STATUS.md` — architecture, roles and what is implemented versus not fully verified.
- `docs/development/development.md` — append-only engineering log.

The project status dated 15 December 2026 describes `immortals-receiver-v2.service` on Module 0, the `module0.local` LAN name, a gateway persistence/cloud-sync role, two-way directory/history/media synchronization work, and media delivery via an SFTP path. It also records several cloud and field acceptance gaps. Verify the live state before modification. The fact that transport tests exist does **not** prove that an LTE path is implemented or accepted.

Do not replace a functioning Zigbee path to add LTE. Add a transport adapter and reuse the existing gateway business logic. Keep backward compatibility with current Zigbee message types during the transition.

### 6.2 One logical gateway service, multiple transport adapters

Recommended design:

```text
Module 1 local record/outbox
        |
        v
Transport manager / sync coordinator
        |                         |
        v                         v
Existing Zigbee adapter      New direct IP adapter over WireGuard
        |                         |
        +-----------+-------------+
                    |
                    v
        SAME Module 0 gateway acceptance path
                    |
        validate -> durable write -> deduplicate -> acknowledge
                    |
                    v
            Existing cloud-sync worker
                    |
                 Firebase
```

The adapter should deal only with delivery and connection health. Validation, record identity, database transactions, conflict resolution, deletion handling and cloud upload status must not be copied into a second LTE-specific implementation.

If the current gateway code cannot accept IP requests without significant refactoring, first define a narrow interface around the existing validator/store. Both the Zigbee handler and new IP handler must invoke that interface. Avoid having the IP path write separately to Firestore or maintain a second patient store.

### 6.3 New direct IP interface

Provide a small authenticated gateway API reachable only through the WireGuard interface. The agent must inspect the current code before choosing whether to add HTTP(S), reuse an existing TLS interface, or extend an existing gateway listener.

Requirements:

- Bind to the Module 0 WireGuard address when practical; otherwise use strict host firewall rules to make the application port VPN-only.
- Use TLS with correct certificate verification even inside the VPN, plus application-level device authentication. WireGuard encrypts the network route; it does not replace record-level validation or authorisation.
- Use request/response IDs and bounded request timeouts. Return structured statuses, not ambiguous `200 OK` for every outcome.
- Restrict each Module 1 peer to the gateway services it needs. Do not expose admin pages, SSH or a general-purpose shell through the field-device API.
- Support authenticated status checks, queued record submission, gateway acknowledgement retrieval, patient-directory pull/cursor, applicable history requests, and media manifest/transfer functions supported by the current contracts.
- Preserve current size limits and use a separate bulk transfer path for large originals. Do not try to push full-resolution camera files repeatedly through Zigbee packets.
- Keep bulk-media SSH host keys pinned/verified, and use the existing checksum/atomic commit behaviour where supported.
- Ensure the IP API and Zigbee handler are idempotent views of the same gateway data path.

Do not invent endpoint names or payloads before reading the current source and protocol documents. Document every new endpoint and schema version in the repository.

### 6.4 Event identity and idempotency

Each event submitted by Module 1 must retain the stable identity already defined by the project. Where the current record format lacks any of these fields, propose an additive migration rather than silently changing legacy IDs. In the current v3 contract the stable event ID is `request_id`, and `device_id` is the persisted field-unit identity while `sender_id` remains the radio address:

- `event_id` (existing v3 field: `request_id`; stable across all retries/transports)
- `device_id`
- `patient_id`
- `session_id` where applicable
- `captured_at` / source timestamp
- `schema_version`
- payload type and integrity/checksum information where relevant
- source/quality/validity flags for measured data
- profile revision or event revision where appropriate

Gateway acceptance must be idempotent. If the same event arrives via Zigbee and LTE because an acknowledgement was lost, Module 0 must recognise the same event ID and return the existing acceptance result without inserting a duplicate. The gateway should acknowledge **after the event has been durably committed** to its local store/outbox. Transport delivery alone is not application acceptance.

Preserve original capture timestamps. A late upload must not masquerade as a fresh reading or overwrite a newer latest reading. Profile updates, profile edit audit history and deletion tombstones must retain the current merge rules and conflict reporting.

### 6.5 Outbox and user-visible status

Keep the current offline-first model and distinguish these states in the Module 1 app and dashboard wherever applicable:

1. **Saved locally** — Module 1 committed the record to its local database.
2. **Waiting to send** — no transport has delivered the record yet.
3. **Sent / awaiting gateway acknowledgement** — bytes were sent, but application acceptance is unconfirmed.
4. **Accepted by gateway** — Module 0 durably stored the record.
5. **Synced to cloud** — Module 0 confirms its cloud-sync worker completed the relevant upload.
6. **Failed / needs attention** — permanent validation/auth error or bounded retries exhausted; the local original is preserved.

Never call a record “synced” solely because the cellular modem is registered, the WireGuard handshake is current, an HTTP request succeeded, or the Zigbee radio delivered a frame.

### 6.6 Transport selection policy

Implement one synchronisation coordinator with measurable link health:

- **Zigbee healthy:** prefer the existing Zigbee transport for normal small records and control messages if the current implementation proves reliable.
- **Zigbee unavailable or no application ACK after configured retries:** try the direct LTE/IP path if the WireGuard endpoint and gateway API are healthy.
- **LTE healthy but Zigbee unavailable:** LTE can carry the same records directly to Module 0.
- **Both available:** choose a deterministic priority policy. Suggested initial policy: Zigbee first for small records, LTE for retry/fallback and supported bulk transfers. Do not send the same event concurrently over both paths by default. If parallel send is later enabled, idempotency must already be tested.
- **Both unavailable:** leave the record in the durable local outbox, expose the offline state, and retry with bounded exponential backoff and jitter.
- **Link flapping:** use a short debounce/hysteresis window and per-path cooldown to prevent constant route switching.
- **Restart recovery:** restore queued deliveries and reconcile gateway ACKs after a process or device restart.

Health must be layered:

| Signal | What it proves | What it does not prove |
|---|---|---|
| Modem reports registered | LTE radio registration | Internet, VPN or gateway availability |
| Packet-data interface has address/route | Local mobile IP configuration | External reachability |
| WireGuard latest handshake is recent | Tunnel peer exchanged encrypted packets | Application handler/store healthy |
| Authenticated gateway health API succeeds | Required gateway application is reachable | Firebase upload completed |
| Zigbee heartbeat/application response | Gateway radio/application path reachable | Cloud upload completed |
| Gateway event ACK | Durable gateway acceptance for that event | Cloud upload completed unless explicitly included |
| Gateway cloud status | Cloud sync worker completed the upload | That a doctor reviewed the record |

Do not rely solely on an unsolicited push from Module 0 to a sleeping or detached Module 1. Use a robust pull/reconciliation mechanism when the field unit reconnects: Module 1 establishes the tunnel, authenticates, asks for pending directory/history/command changes using its durable cursors, applies the response transactionally, and acknowledges its cursor. Server-initiated messages can be added only if the running tunnel and service lifecycle support them.

### 6.7 Media transfer

The current project separates small record data from large originals, with SFTP/checksum work already described in the engineering history. Keep that design unless source inspection shows it has changed:

- Avoid transmitting high-resolution photographs through Zigbee record packets.
- Prefer SFTP or another verified resumable, authenticated direct transfer to Module 0 over the WireGuard tunnel for large media.
- Keep a local file until the required remote size/hash verification and gateway acknowledgement succeed.
- Include patient/session/event association in a manifest, and verify the manifest and original file separately.
- Transfer metadata first where useful, then media, and expose separate UI status for each.
- Deduplicate by stable media identity and checksum; support interrupted/restarted uploads.

The gateway remains responsible for sending the verified original to cloud storage. Module 1 must not upload directly to Firebase Storage.

## 7. Configuration and service design

### Module 0

- Static DHCP reservation for the gateway's Ethernet/LAN address, unless a fixed LAN address is explicitly managed another way.
- WireGuard service enabled at boot only after interface/network configuration and keys are valid.
- Existing `immortals-receiver-v2.service` remains the Module 0 gateway service; update it only after examining startup dependencies and current deployment.
- Gateway API only reachable on the VPN interface or protected equivalently by host firewall rules.
- Current Firebase credentials remain only on Module 0, with restrictive filesystem permissions and the existing least-privilege service-account design.
- Existing Zigbee receive path and cloud worker must continue working if WireGuard/LTE is down.

### Module 1

- LTE modem/network manager service starts on boot and recovers from temporary registration/data failures.
- WireGuard starts/reconnects when an LTE IP route exists and retries on change of mobile IP.
- Sync coordinator monitors the Zigbee adapter and direct VPN/API path independently.
- Store all network credentials/config in root-owned configuration or a documented protected configuration directory. Do not include private keys, APN credentials, SIM PIN, patient records or tokens in Git, logs or screenshots.
- Avoid putting private keys in environment variables printed in diagnostics. Use file permissions and a supported secret-management approach.
- If the modem fails or loses signal, sensor acquisition and patient recording continue.

### Firewall and exposed services

- On the upstream Module 0 router, forward only the configured WireGuard UDP port to Module 0.
- On Module 0, allow that UDP port from the public interface. Restrict gateway API and bulk SFTP to `wg0`/the VPN subnet.
- Do not expose TCP 22/SSH, SQLite/database ports, debug servers or a general gateway API directly to the public WAN.
- Keep Module 1's WireGuard `AllowedIPs` narrow (only the gateway tunnel IP/services needed), not `0.0.0.0/0`, unless there is a separately documented full-tunnel requirement.
- Install WireGuard peer keys per physical field unit and revoke the individual peer when a device is lost/retired.

## 8. Step-by-step implementation plan

### Phase 0 — Repository and device reconnaissance

1. Read the current master plan, implementation status, Module 1 wiring guide, Module 1 README/protocol, Module 0 README/protocol and latest development log.
2. Inspect current deployed source/commit and systemd units on both Pis. Verify live service names, config paths, addresses, listeners, firewall/network manager and storage paths. The notes in project docs are a starting point, not a substitute for live discovery.
3. Identify current Zigbee USB carrier, XBee variant, available USB ports, main battery, fuse/BMS, DC/DC module and actual measured loads.
4. Trace the current send/ack/directory/history/media code. Identify which transport tests already exist and which are mocked.
5. Make a versioned source/config backup and a verified SQLite backup before changing anything. Do not roll back data using an old database snapshot without owner approval.
6. Record the findings and uncertainties in the engineering log. No code changes in this phase.

**Exit criteria:** the agent can diagram the current code and wiring, name the true gateway endpoint/services, and list verified versus unknown hardware facts.

### Phase 1 — Prove direct Module 0 internet reachability

1. With the network administrator's approval, determine the Module 0 Ethernet LAN address, upstream WAN address and actual inbound policy.
2. Confirm a public IPv4 port-forward or reachable IPv6 option is available.
3. Reserve Module 0's LAN address and choose a WireGuard UDP port.
4. Configure the external router/firewall and Module 0 host firewall with a minimal rule set; keep SSH private.
5. Test from a genuinely external network, not from the same LAN only. Confirm WireGuard can establish a direct peer handshake.
6. If the provider/network cannot support inbound access, stop and report the network dependency; do not create an unapproved relay workaround.

**Exit criteria:** direct internet-to-Module 0 WireGuard endpoint is demonstrated and the gateway is not exposing unintended services.

### Phase 2 — LTE hardware proof of concept

1. Select a USB LTE modem/carrier after band/coverage and Linux interface review.
2. Insert a test SIM with active data. Test in the actual expected field region(s).
3. Validate modem, SIM registration, APN, packet-data interface and DNS without changing the existing Zigbee service.
4. Measure electrical current and rail stability on a current-limited supply first, then on the actual protected battery supply.
5. Test repeated LTE attach, signal loss/recovery, modem reset and cold boot.
6. Run Zigbee plus LTE concurrently to detect power, EMI, USB and thermal issues.

**Exit criteria:** Module 1 has stable outbound data connectivity on the selected modem; no brownout or interference with Zigbee; measured power fits the approved power budget.

### Phase 3 — Direct WireGuard tunnel

1. Generate unique keys locally and install root-owned configs on Module 0 and Module 1.
2. Start and validate `wg0`; make the route limited to the gateway tunnel address.
3. Test handshake on the LTE path and automatic recovery after an IP change or coverage interruption.
4. Confirm Module 1 can reach only the intended gateway VPN services and cannot reach unrelated LAN hosts.
5. Restart both machines and cold boot Module 1 on LTE with no Zigbee range.

**Exit criteria:** stable, authenticated, encrypted direct IP path from Module 1 to Module 0 with no intermediary relay.

### Phase 4 — Gateway API and common acceptance path

1. Add or adapt the smallest required IP API on Module 0 after inspecting existing Module 0 gateway source.
2. Reuse the same validation and durable store used for Zigbee submissions.
3. Add application authentication, schema-version checking, request-size limits, timeouts, and rate limits.
4. Return an acknowledgement only after durable acceptance. Include stable event ID and acceptance status.
5. Reuse current directory/history/acknowledgement contracts. Do not invent parallel record schemas.
6. Verify TLS certificate/hostname or the documented certificate-pinning approach, plus device auth, from Module 1.
7. Keep the IP API inaccessible from the public WAN except through the established VPN route.

**Exit criteria:** a test record can be sent through the direct tunnel, durably committed once to Module 0, and read back/acknowledged with the correct identity.

### Phase 5 — Transport manager in Module 1

1. Introduce a transport abstraction only where needed. Preserve the existing Zigbee implementation and protocol compatibility.
2. Add direct IP delivery via the Module 0 API/SFTP path.
3. Add layered status checks, deterministic route priorities, retry/backoff, cooldown and durable state transitions.
4. Reuse the same event ID when retrying over another transport.
5. Add reconnect directory/history pull with durable cursors and explicit conflict/tombstone handling.
6. Surface separate link statuses in logs/API/UI: Zigbee, LTE registration, mobile IP, WireGuard, gateway app and cloud sync.
7. Preserve capture and sensor worker independence; network retries must never block measurement capture or patient saving.

**Exit criteria:** a field unit synchronises over Zigbee alone, LTE alone, or neither; switching between transport paths preserves data and never duplicates events.

### Phase 6 — Large media and two-way behaviour

1. Route large media directly to Module 0 over the tunnel using the current safe SFTP/bulk path or a reviewed equivalent.
2. Test interrupted uploads, restart, checksum mismatch, repeated upload and remote reconciliation.
3. Test gateway-created patients, edits, deletion tombstones and cloud-originated updates returning to Module 1 over LTE when Zigbee is out of range.
4. Verify all updates maintain revisions, patient/session association and the current audit semantics.

**Exit criteria:** media and directory/history updates complete correctly over either path and the gateway remains the sole cloud bridge.

### Phase 7 — Field acceptance and release

1. Run the full test matrix below with simulated/fictional patients first.
2. Verify battery runtime and thermal operation with cellular and Zigbee enabled.
3. Review security posture and ensure secrets are absent from source/logs.
4. Update wiring docs, BOM, network topology, systemd installation/rollback guide and implementation status.
5. Append an accurate entry to the development log with changed files, commands, test results, known gaps and rollback.
6. Do not mark the feature “Done and verified” until it passes on the physical target devices and target internet/carrier path.

## 9. Required test matrix

All data tests should use synthetic patients until security, privacy and clinical gates are approved.

| Test | Setup | Expected result |
|---|---|---|
| Zigbee-only baseline | LTE disabled; Module 1 in range | Existing workflow continues without regression. |
| LTE-only | Disable or shield Zigbee; LTE active | Module 1 reaches Module 0 directly over WireGuard and sends/receives data. |
| Both links up | Zigbee and LTE available | Deterministic preferred-route policy; a single event appears once. |
| Neither link | Zigbee absent and LTE disabled/no signal | Local saving works; event remains queued; UI says pending/offline. |
| Lost Zigbee ACK | Gateway accepted event but ACK intentionally dropped | Retry through same or LTE path; gateway deduplicates by stable event ID. |
| Lost LTE response | API response dropped after durable commit | Retry does not create a duplicate. |
| Module 1 reboot | Queued records and LTE config present | Service reconnects; pending outbox and cursor recover. |
| Module 0 reboot | Gateway restarts during transfer | Module 0 recovers durable data; Module 1 retries safely. |
| LTE IP changes | Force data-session reconnect | WireGuard endpoint recovers and data sync resumes. |
| Weak/no cellular signal | Move into/out of coverage | Local capture never blocks; reconnect/backoff is bounded and visible. |
| Module 0 WAN outage | Gateway Ethernet/WAN interrupted | Gateway queues locally; Module 1 can still deliver if the direct endpoint remains reachable locally/through approved route; cloud state remains pending. |
| Module 0 public reachability absent | Remove port-forward/firewall rule in a controlled test | LTE path reports gateway unreachable; no fallback relay is silently used. |
| Invalid key/peer | Wrong WireGuard key | Tunnel rejected. |
| Invalid application credential | Correct VPN peer, wrong app credential | Gateway API rejects; no patient data exposed. |
| Firewall isolation | Tunnel peer tries other LAN IP/services | Only explicitly allowed gateway service(s) are reachable. |
| Directory create/edit/delete | Apply change at Module 0/cloud, Module 1 out of Zigbee range | LTE reconciliation updates cache/revision/tombstone and survives restart. |
| Conflict | Different revisions arrive out of order | Current documented merge/conflict logic applies; no silent overwrite. |
| Large original | Upload a large photo over LTE; interrupt midway | File remains local until verified delivery; retry resumes/reconciles; checksum matches. |
| Simultaneous load | Pi 5 sensors, XBee, modem and media transfer active | No unexplained reset, undervoltage, radio loss or acquisition block. |
| Cloud outage | Module 0 keeps internet link but cloud endpoint unavailable | Gateway queues; records remain gateway-accepted but not cloud-synced. |
| Usage/idle | Leave LTE idle over a measured period | Data usage matches chosen heartbeat/keepalive policy; modem power is within budget. |
| Long soak | Repeated session and transport switching | No unbounded queue growth, duplicate events or stuck sync states. |

## 10. Security and patient data safeguards

- Module 1 has no Firebase service-account credentials and no direct database/Storage writes.
- Only Module 0 runs the gateway's cloud-sync identity.
- Use unique WireGuard peer keys per field unit; revoke a lost/retired unit without rotating every device.
- Keep gateway API credentials/certificates distinct from WireGuard keys. Apply least privilege and certificate verification.
- Expose only the WireGuard UDP endpoint on the public side. Keep management services private.
- Restrict logs: never log transcript text, full patient payloads, API secrets, private keys, SIM PINs or session tokens. Prefer event IDs and reason codes.
- Keep operating-system, VPN, API and bulk-transfer credentials in protected files/configuration with restrictive permissions; exclude them from Git and backups intended for publication.
- Apply request-size, timeout and rate limits; reject invalid schemas and unexpected patient/device IDs.
- Verify record identity and synchronisation permissions at Module 0. Connectivity must not bypass existing patient authority/role rules.
- Ensure offline queue files/databases and media permissions are restrictive, and document retention and secure device retirement procedures.
- Keep data capture and cloud-transfer consent requirements from the AMAR project. Connectivity is not authorization to capture, store or share a patient's information.

## 11. Diagnostics and operator status

The agent should provide a protected diagnostic view or command-line status that shows, without secrets:

- Zigbee radio detected / unavailable; last application heartbeat/ACK.
- LTE modem model/interface; SIM ready; registration state; signal-quality value if supported; IP interface and route.
- WireGuard state and age of last handshake (never expose private keys).
- Gateway API health and last successful application acknowledgement.
- Queue counts/bytes by status, oldest pending time, last successful gateway acceptance, and last confirmed cloud sync.
- Last error category and retry time.
- Current transport choice and reason for the choice.

Use explicit unknown/stale status if a source cannot be reached. Never infer “cloud synced” from the modem's signal bars.

## 12. Rollback and failure containment

- Preserve the existing Zigbee-only baseline and deploy LTE support as an additive feature behind a configuration flag.
- If the LTE modem, VPN or API is not ready, disable that path and keep the known-good Zigbee/ offline behaviour intact.
- Back up source, service units, network/firewall config and databases before deployment. Keep secrets out of ordinary source archives.
- Test the rollback procedure on the bench: stop new LTE API/WireGuard services, return route priority to the original Zigbee transport, and verify patient records/outboxes are preserved.
- Do not delete an outbox or recreate a database as a method of switching transports.
- Keep the development log append-only; record failed checks and recovery steps.

## 13. Agent instructions and expected deliverables

The engineering agent must work in this order, not immediately generate guessed wiring/code:

1. **Inspect first:** read project master/status/log and current Module1_v2/Module0_v2 source, deployment configs, test suites, protocol docs and live service/network state. Distinguish repo evidence from actual hardware proof.
2. **Report the network prerequisite:** state whether Module 0 has a public/reachable endpoint, who controls the Ethernet router and whether direct inbound UDP is permitted. Do not mark direct LTE as proven until tested from outside the gateway LAN.
3. **Report exact hardware choices:** identify modem/carrier SKU, SIM format, LTE bands, antenna(s), input supply and current budget. Do not guess from marketplace titles.
4. **Produce a circuit/BOM revision:** use the actual battery and regulator specifications; show a fused/protected supply path and separate signal/data path; do not disturb the XBee circuit.
5. **Implement in small commits:** add WireGuard/install documentation and test first, then the gateway IP handler, then Module 1 transport coordinator, then media and status. Keep the Zigbee-only operation available at each stage.
6. **Use shared gateway code:** new IP traffic must enter the existing durable acceptance/store logic. Do not make a second Firebase client on Module 1 or duplicate the patient database logic.
7. **Test with synthetic data:** run unit tests, simulated loss/retry/deduplication tests, then Pi-to-Pi tests over Zigbee-only and LTE-only. Record exact test evidence and skipped tests.
8. **Update documentation/BOM:** revise Module 1 wiring guide, hardware index, network/topology diagram, service installation, configuration template with placeholders, troubleshooting, and acceptance checklist.
9. **Update the append-only development log in the same commit** as source/doc changes. Include changed paths, why, validation, known risks and rollback.
10. **Never claim success from code inspection alone.** Hardware power, external reachability, LTE carrier coverage, cloud sync and field reliability need their own acceptance evidence.

### Required deliverable bundle

- Updated architecture/data-flow diagram.
- Module 0 WAN/reachability configuration guide.
- Module 0 and Module 1 WireGuard setup/uninstall/rollback scripts or documented commands.
- Protected example configs with placeholders only.
- Cellular modem wiring schematic, connector/pin table and power calculations.
- BOM revision with exact SKUs and purchase constraints.
- Gateway API/protocol documentation and security review.
- Transport-manager implementation with unit/integration tests.
- LTE-only, Zigbee-only and dual-link end-to-end test report.
- Updated Module 1 network status and operator troubleshooting instructions.
- Development-log entry and implementation-status update.

## 14. Open decisions to resolve before production

1. **Module 0 public reachability:** public IPv4 + port forwarding, or direct IPv6. This is a prerequisite for no-relay direct LTE access.
2. **Cellular modem:** choose after exact India carrier coverage/bands, Linux interface support and power specifications are verified.
3. **Preferred transport:** initial proposal is Zigbee first for small records, LTE as direct fallback and for supported large media; confirm desired data/energy/cost trade-off.
4. **LTE always-on policy:** continuously maintain the VPN for timely return messages, or bring it up on demand to conserve battery/data. Measure reconnect latency and data usage before deciding.
5. **Gateway API implementation:** reuse current TLS/IP interfaces if suitable; otherwise add the smallest compatible API that feeds the existing gateway storage path.
6. **Per-device provisioning:** decide how keys/certificates are securely installed, backed up, rotated and revoked in production.
7. **Operational rollout:** confirm what cellular data budget and coverage checks are required for each field deployment location.

## 15. References

### AMAR project materials (authoritative for project-specific contracts)

- `docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md` — core Module 1/gateway/cloud roles, patient/session data, offline queues and sync semantics.
- `docs/planning/IMPLEMENTATION_STATUS.md` — dated implementation status, Module 0 service and remaining acceptance gaps.
- `docs/hardware/MODULE1_MAIN_WIRING.md` — Module 1 battery, Pi 5, XBee, power branches and current hardware assumptions.
- `docs/hardware/README.md` — module guide index.
- `Module1_v2/` — Module 1 data/patient/protocol contracts, tests and validation.
- `Module0_v2/` — Module 0 gateway store/cloud sync, tests and validation.
- `docs/development/development.md` — append-only development decisions and test evidence.

If the repository layout has changed, discover the current paths; do not create duplicate documentation folders merely to match these names.

### External technical references

1. WireGuard quick start and NAT/firewall persistent keepalive: https://www.wireguard.com/quickstart/
2. Raspberry Pi official power-supply and USB-peripheral power documentation: https://www.raspberrypi.com/documentation/computers/raspberry-pi.html
3. SIMCom official SIM7600 product/variant frequency-band table: https://www.simcom.com/product/SIM7600.html
4. SIM7600 family hardware design reference (confirm the exact board and revision before circuit design): https://simcom.ee/documents/SIM7600E/sim7600g_sim7600g-h_hardware_design_v1.00.pdf

External hardware documentation is a reference, not proof that any one board or carrier is currently available, locally compatible or suitable for the final AMAR design. Verify the exact SKU, revision and operator coverage before purchase.

---

## Final architectural rule

**Module 1 communicates directly with Module 0 using either Zigbee or LTE through a direct WireGuard tunnel. Module 0 alone validates and durably accepts device records, and Module 0 alone synchronises those records with Firebase. There is no separate application relay. If Module 0 cannot be made publicly reachable through its Ethernet-side network, direct LTE reachability is blocked until the network is changed; do not hide that limitation by introducing a middleman.**

**Current deployment note (29 December 2026):** Zigbee remains the enabled transport. The GSM/LTE/direct-IP path is implemented behind a disabled configuration flag and is enabled only after the hardware, SIM, WireGuard tunnel and Module 0 reachability phases above are completed and verified.
