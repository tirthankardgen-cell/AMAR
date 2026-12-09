# Inventory and purchasing

| Record | Purpose |
|---|---|
| [Current inventory](Inventory.md) and [editable workbook](Inventory.xlsx) | Stock, identification, and parts allocated to Module 3. In Excel, filter `Module 3 qty` to values greater than zero. |
| [Rana Electronics register](Immortals_Rana_Electronics_Purchase_Register_UPDATED.md) and [source workbook](Immortals_Rana_Electronics_Purchase_Register_UPDATED.xlsx) | Supplier record of 27 purchase lines totaling ₹6,075. Invoices and quantities used in a build have different meanings. |
| [17 November purchase checklist](Immortals_Purchase_BOM_Print.pdf) | Printed procurement estimate for automatic BP inflation and the selected fixed-focus camera. Priced lines total ₹11,408.40. |
| [17 November editable costing](Immortals_Purchase_BOM.xlsx) | Includes other BP and camera choices and battery calculations. Saved selection totals ₹10,535.48. |
| [16 November purchase costing](history/Immortals_Purchase_Only_BOM_Dec15_2026-11-16.xlsx) and [research BOM](history/Immortals_Prototype_BOM_2026-11-16.xlsx) | Historical cost and power estimates retained with their assumptions. |

## Components by module

| Module | Main components | Allocation or procurement status |
|---|---|---|
| Module 1 — Raspberry Pi 5 main unit | Pi 5, ADS1115, AD8232, MAX30102 and XBee. Proposed additions include Nano ECG isolation, GPS, HX710B and actuator drivers. | The current sender uses ADS1115 for ECG. Check the stock and driver protection for each actuator before allocating parts to the proposed wiring. |
| Module 2 — Raspberry Pi Zero 2 W touchscreen tab | Waveshare 7-inch display, 5 MP camera, two INMP441 microphones, GY-906 and proposed INA219 battery monitoring. | Confirm the Zero 2 W is available from the other project. The battery regulator and dock interface remain open. |
| Module 3 — ESP32 weight and height station | ESP32, four three-wire cells, HX711, VL53L0X and a single-cell supply with a two-pin dock. | The [allocation table](Inventory.md#module-3-parts-in-use-or-allocated) records exact stock quantities, including the sole MT3608. |

Use the [module wiring guides](../README.md) for physical connections. The earlier by-module purchasing PDF uses superseded station numbers and is filed with the [archived source documents](../../../archive/README.md).
