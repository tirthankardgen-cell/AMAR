# Hardware references

The original [Raspberry Pi 5 sensor wiring guide](Raspberry_Pi_5_Sensor_Wiring_Guide.docx)
is preserved without editing. Its text and wiring tables are also included in
Appendix C of the [master project plan](../planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md).

The guide describes the earlier Pi 5 sensor wiring. Use master Sections 4, 9, 12,
13, and 15 for the intended sensor inventory, measurement interpretation,
validation, and unresolved hardware choices. DHT22/BMP180 removal candidates,
temperature choice, weight/height/BP additions, power, and enclosure requirements
are tracked in the [implementation status index](../planning/IMPLEMENTATION_STATUS.md).

## Purchasing and prototype

Build the ESP32 station using the [current Module 3 wiring guide](MODULE3_SCALE_WIRING.md).
Current numbering is Module 1 for the Pi 5 main unit, Module 2 for the Pi tab
and Module 3 for weight and height. The scale uses a two-pin power dock and
continues sampling while docked.

The [8 December prototype and project review](PROTOTYPE_REVIEW_2026-12-08.md)
reconciles the updated three-module wiring with the current Sender v2 release
and lists the checks required for the 15 December bench demonstration.

Use the [BOM index](bom/README.md) for the latest supplied print checklist,
editable workbook and explicitly dated historical research. The
[16 November prototype notes](PROTOTYPE_ARCHITECTURE_2026-11-16.md) retain the
original decisions; the BOM index records the later supplied document differences.
