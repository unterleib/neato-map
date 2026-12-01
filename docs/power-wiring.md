# Power wiring with a 5 V buck converter

![Power wiring](images/power_wiring.png)

The robot's Wi-Fi module header only supplies **3.3 V**. The DFPlayer wants
5 V, so a small buck converter (set to 5.0-5.1 V, measured with a multimeter
before anything is connected) feeds it from another supply point in the
robot. The header then only carries the UART lines and GND, plus 3.3 V where
needed.

Two variants, depending on the ESP board:

| | ESP power | DFPlayer power | Header 3V3 |
|---|---|---|---|
| A: ESP 5V pad damaged | header 3V3 -> ESP **3V3** pin | buck 5 V | used |
| B: ESP 5V pad OK | buck 5 V -> ESP **5V** pin | buck 5 V | not connected |

Both variants:
- One common ground: header GND, buck OUT-, ESP GND, DFPlayer GND.
- UART to the robot: header TX -> ESP GPIO6 (RX), ESP GPIO7 (TX) -> header RX.
- DFPlayer: ESP GPIO4 -> 1 kOhm -> DFPlayer RX, DFPlayer TX -> GPIO5,
  BUSY -> GPIO3, speaker on SPK_1/SPK_2 (never GND), 470 uF / 16 V across
  DFPlayer VCC/GND right at the module.
- Never put 5 V on the ESP's 3V3 pin.

Variant A notes:
- The ESP32-C3 SuperMini runs fine from 3.3 V on its 3V3 pin (its regulator is
  bypassed). The header used to power a Wi-Fi module, so it can deliver the
  ESP's Wi-Fi current peaks.
- With USB plugged in, the board's own regulator also drives 3V3. Short USB
  sessions for flashing are fine; prefer OTA updates once it is in the robot.

The diagram is generated: `python3 hardware/make_power_wiring_svg.py out.svg`.
