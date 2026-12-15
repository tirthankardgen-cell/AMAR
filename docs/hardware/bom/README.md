# AMAR inventory and purchasing

| Record | Purpose |
|---|---|
| [Current inventory and battery power gaps](Inventory.md) and [editable workbook](Inventory.xlsx) | Owner-confirmed stock and power allocations across all three modules. In Excel, filter `Module 3 qty` to values greater than zero for the scale pick list. |
| [Rana Electronics register](Immortals_Rana_Electronics_Purchase_Register_UPDATED.md) and [source workbook](Immortals_Rana_Electronics_Purchase_Register_UPDATED.xlsx) | Supplier record of 27 purchase lines totaling ₹6,075. Invoices and quantities used in a build have different meanings. |
| [17 November purchase checklist](Immortals_Purchase_BOM_Print.pdf) | Printed procurement estimate for automatic BP inflation and the selected fixed-focus camera. Priced lines total ₹11,408.40. |
| [17 November editable costing](Immortals_Purchase_BOM.xlsx) | Includes other BP and camera choices and battery calculations. Saved selection totals ₹10,535.48. |
| [16 November purchase costing](history/Immortals_Purchase_Only_BOM_Dec15_2026-11-16.xlsx) and [research BOM](history/Immortals_Prototype_BOM_2026-11-16.xlsx) | Historical cost and power estimates retained with their assumptions. |

## Components by module

| Module | Main components | Allocation or procurement status |
|---|---|---|
| Module 1 — Raspberry Pi 5 main unit | Pi 5 with USB XBee, ADS1115, AD8232, MAX30102, INA219 pack monitor, main battery, dedicated Pi supply, 12 V actuator buck and two 5 V dock bucks. | Identify the pack and blue buck. Confirm Pi USB-C delivery, cell protection, balance charger, fusing, both dock current limits and three flyback paths. Verify the INA219 shunt against the measured pack current. The owned Pi wall adapter is for testing only. |
| Module 2 — Raspberry Pi Zero 2 W touchscreen tab | Waveshare display, camera, two microphones, GY-906, buzzer and a single-cell charger/diode/boost circuit. | One dock pair, TP4056 and dual diode are allocated. Obtain one additional load-rated booster. Confirm Zero availability, cell and screen draw. The tab has no battery monitor, since the single INA219 belongs to Module 1. |
| Module 3 — ESP32 weight and height station | ESP32, four three-wire cells, HX711, VL53L0X and a single-cell supply with a two-pin dock. | The [allocation table](Inventory.md#module-3-parts-in-use-or-allocated) records exact stock quantities, including the sole MT3608. |

Use the [module wiring guides](../README.md) for physical connections. The earlier by-module purchasing PDF uses superseded station numbers and is filed with the [archived source documents](../../../archive/README.md).
