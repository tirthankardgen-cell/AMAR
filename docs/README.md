# AMAR documentation

## Build a module

| Module | Build guide | Software and bench evidence |
|---|---|---|
| Module 0 — Raspberry Pi 5 gateway | [Gateway wiring](hardware/MODULE0_GATEWAY_WIRING.md) | [Gateway v2](../Module0_v2/README.md) and [validation](../Module0_v2/VALIDATION.md) |
| Module 1 — Raspberry Pi 5 main unit | [Main-unit wiring](hardware/MODULE1_MAIN_WIRING.md) | [Module 1 v2](../Module1_v2/README.md) and [Module 1 validation](../Module1_v2/VALIDATION.md) |
| Module 2 — Raspberry Pi Zero 2 W touchscreen tab | [Tab wiring](hardware/MODULE2_TAB_WIRING.md) | [Touchscreen app and kiosk](../Module2_Tab/README.md) and [local links](architecture/HARDWARE_INTERFACES.md) |
| Module 3 — ESP32 weight and height station | [Station wiring](hardware/MODULE3_SCALE_WIRING.md) | [Firmware and BLE format](../Module3_Scale/README.md) and [bench measurements](../Module3_Scale/tests/BENCH.md) |

Both Zigbee XBee PRO S2B radios wire directly to Raspberry Pi 5 GPIO UARTs; use the [Zigbee to Pi 5 connection plan](hardware/ZIGBEE_PI5_CONNECTION_PLAN.md) for the shared pin map and UART rules before either build. For the bench, use the [printable wiring guide](hardware/MODULE_WIRING_GUIDE.pdf). Check parts against the [inventory](hardware/bom/Inventory.md) and [purchase records](hardware/bom/README.md).

The [19 December project dossier](planning/AMAR_PROJECT_DOSSIER.md) provides historical context. The [proposed Module 1 pin mapping](hardware/AMAR_Module1_Wiring_and_Pin_Mapping.md) supplements the current build guide.

## Project and component references

| Subject | References |
|---|---|
| Requirements and verification | [Master plan](planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md) and [implementation status](planning/IMPLEMENTATION_STATUS.md) |
| Architecture | [Module interfaces](architecture/HARDWARE_INTERFACES.md) and [architecture drawings](architecture/README.md) |
| Gateway and radio | [Gateway guide](../Module0_v2/README.md), [validation](../Module0_v2/VALIDATION.md), [Zigbee to Pi 5 connection plan](hardware/ZIGBEE_PI5_CONNECTION_PLAN.md) and [Zigbee protocol](../Module1_v2/ZIGBEE_PROTOCOL.md) |
| Offline speech | [Hindi/Bengali tester](../Speech_Test_Phase3/README.md) and [model validation](../Speech_Test_Phase3/VALIDATION.md) |
| Website and patient dashboard | [Website architecture and access plan](planning/AMAR_WEBSITE_ARCHITECTURE.md), [website guide](https://github.com/tirthankardgen-cell/AMAR-Connect/blob/main/README.md) and [website development log](https://github.com/tirthankardgen-cell/AMAR-Connect/blob/main/docs/development.md) |
| Research | [Patent-search briefs, notes and keyword expansion](research/patents/README.md) |
| Repository maintenance | [Repository map](development/REPOSITORY_MAP.md), [structure and deployment paths](development/PROJECT_STRUCTURE.md), [local checks](../tools/project/README.md) and [development log](development/development.md) |
| Previous releases and sources | [Module 1 baseline](../Module1/project.md), [Module 0 baseline](../Module0/project.md), [archive index](../archive/README.md) and [move record](development/organization/2026-12-09-moves.json) |

Dated hardware measurements and BOM receipts are listed in the [evidence index](../artifacts/README.md).
