# Patient protocol v3

The fixed 20-byte header is `>2sBBIIHHI`: `IM`, version 3, compression flag 1,
32-bit transport session, 32-bit sequence, fragment index/count, and compressed
CRC32. Payloads remain at most 84 bytes at 115200 UART baud. Compressed messages
are limited to 64 KiB and decoded JSON to 256 KiB; four incomplete assemblies and
a 60-second assembly timeout bound gateway memory.

Every JSON event contains `schema_version:3`, `message_type`, `sender_id`,
`session_id` matching the header, `sequence`, and a UUID `request_id`.
Module 1 events also carry the persistent field-unit `device_id` (for example
`AMAR-M1-PROTO-001`); `sender_id` remains the radio transport address. For
backward compatibility a missing `device_id` resolves additively to `sender_id`,
and a reading's `device_id` must match its envelope.

| Type | Direction | Content |
|---|---|---|
| `patient_list_request` | Module 1 → gateway | Directory cursor (`since`, 0 or absent = from the start) or legacy page `offset`; `limit` 1–10 |
| `patient_list_page` | Gateway → Module 1 | At most ten validated profiles and `deleted` tombstones in change order, `cursor`, `more`; legacy `next_offset` |
| `patient_push` | Module 1 → gateway | One to eight profiles (registration or correction) with revision metadata |
| `patient_push_ack` | Gateway → Module 1 | Per-patient saved/same/stale/conflict/rejected, plus the gateway copy on stale/conflict |
| `patient_submit` | Module 1 → gateway | Immutable patient profile, monitoring-session UUID, started_at, complete recorded reading |
| `submission_ack` | Gateway → Module 1 | pending/uploaded/rejected, with request ID matching submission |
| `submission_status_request` | Module 1 → gateway | Persisted submission receipt lookup |
| `submission_status` | Gateway → Module 1 | pending/uploaded/rejected/unknown |
| `history_request` | Module 1 → gateway | Patient ID, optional capture-time cursor, `limit` 1–6, `latest` for the newest capture only |
| `history_page` | Gateway → Module 1 | Clinical events oldest first, `cursor`, `more`; `latest` returns one newest record with `more=false`; `original_base64` removed |
| `media_manifest_request` | Module 1 → gateway | Patient ID, media cursor, `limit` 1–10 |
| `media_manifest_page` | Gateway → Module 1 | Inbox file names, kind, capture time, session, size, SHA-256, `cursor`, `more`, `pending` |

Profiles use the same `IMM-YYYYMMDD-DEVICE8-COUNTER` patient ID shown to the
operator and used in Firestore. A separate UUID is saved internally. The nested
reading preserves the established sensor schema, all groups/units/statuses,
available full waveforms, explicit patient/session/device IDs, capture time,
and `recording_mode:submitted_snapshot`.

Directory profiles also carry `profile_revision` and `updated_at`. A strictly
newer copy wins; identical copies are a no-op; equal revisions with different
`name`/`age`/`sex`/`mobile_number` are reported as a conflict and the gateway
keeps its copy. `patient_submit` keeps the immutable registration envelope, so a
correction never rewrites an earlier submission. A gateway that receives an
`offset` request still answers an older Module 1, and a Module 1 that receives a page
without `cursor` follows legacy `next_offset`.

A deletion is a tombstone (`patient_id`, `deleted_at`, `revision`) in the same
`patient_list_page` and cursor space as changed profiles. The gateway records one
when a patient is deleted locally or disappears from a complete Firestore listing;
Module 1 then deletes its copy, projected history and queued correction, and
closes an open encounter. Tombstones are durable on both modules, so a late page or
push cannot recreate a deleted patient, and `patient_push` for a deleted ID is
answered `rejected`.

Media files are named `{event UUID}-{sha256}.blob` and are fetched from the shared
gateway SFTP inbox, not over the radio. The manifest only lists files already
finalized on disk; `pending` counts uploads still queued from the cloud.

Recording creates a local draft. Only Send to Gateway releases it to the outbox.
Duplicate RF/application deliveries remain safe: v3 reassembly allows a repeated
message to be processed so a lost ACK can be regenerated, while durable stores
reject a submission ID reused with changed contents. Cloud history keys use the
submission UUID. Patient lists/status do not transmit unsubmitted sensor data.

The gateway acknowledges only after durable local storage. A pending ACK does
not mean Firebase upload completed; an uploaded status does. No cloud call runs
in either radio worker. Module 1 polls incomplete cloud receipts and retries
unacknowledged submissions with their original IDs and values.

## Transport and device identity (29 December 2026)

The v3 event contract above is shared by both direct Module 1 → Module 0
transports in the [dual-connectivity target](../docs/planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md).
Zigbee is the enabled primary transport. The optional direct-IP transport is
disabled by configuration until GSM/LTE and WireGuard are provisioned: Module 1
posts `{"message": <v3 event>}` to Module 0 at `POST /api/gateway/v1/message`
with `Authorization: Bearer <token>` and receives `{"ok": true, "response": <v3
response event>}`; `GET /api/gateway/v1/health` performs the authenticated health
check. Module 0 runs the same validation, durable acceptance, idempotency and
cloud path for both transports, and `request_id` remains the stable event ID
across retries and transport switches. The prototype field-unit identity is
`AMAR-M1-PROTO-001`, persisted once in Module 1's SQLite `sync_state` and
propagated through patients, readings and Firestore; recorded patient profiles,
readings and sessions keep `device_id` alongside the radio `sender_id`.
