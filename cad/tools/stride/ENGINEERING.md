# Stride mechanical and electrical sizing

**Concept for a supported bench prototype.** No hardware, printed fits, flight, gait, thrust or endurance tests have been performed. The phone lies face up. The walking base and flight frame replace one another on a common case. The phone supplies neither module with power. The flight module needs a pilot and an independent radio.

## Cost and installed mass

The [parts list](../../src/stride-parts.json) has one source per quoted component. Prices are USD for each entire row. Custom parts are allowances. The mass of a purchased blank counts only the pieces installed. Reproduce the calculations with `node tools/stride/check.mjs`.

| Assembly | Parts | Mass without phone | Mass with phone |
| --- | ---: | ---: | ---: |
| Case and capture frame | $48.00 | 41 g | 262 g |
| Case with walking deck | $556.30 | 193.7 g | 414.7 g |
| Case with flight frame | $410.43 | 557.2 g | 778.2 g |

One of each module plus one case costs **$918.73** before labor, tools, shipping, tax, charger, transmitter, test equipment and any required flight identification hardware. Weigh the assembled system with all retention, wiring and protective hardware.

## Fit and interfaces

* [Apple specifies](https://support.apple.com/en-us/111828) 159.9 × 76.7 × 8.25 mm and 221 g. Measure the camera island, buttons, port and screen edge separately against a physical dummy and the [Apple accessory drawings](https://developer.apple.com/accessories/). Nominal shell size is 164 × 81 × 11.5 mm with a 1.4 mm back. This excludes camera lip, locks, hinges, cells and folded hardware. The nominal bumper volume of 17.49 cm³ leaves about 6.5 g for pads and variation within the 24 g shell allowance at an assumed polymer density of 1 g/cm³.
* Coordinates below use X across the screen, Z along the phone and Y toward the viewer. The case center is the origin. Four M2 locations are at X ±25 and Z ±24 mm. Structural loads need a supported metal frame around the phone, captive fasteners, positive corner stops and an independent short restraint outside all rotor discs. The thin shell alone has no flight load rating. Verify that no fastener can press into the phone.
* Locate the four hip centers at X ±39, Z ±51 mm. The working CAD pivot is 22.5 mm below the phone center to clear the case. The visual model uses a shallower mount. Allow at least 16 mm locally for the walking battery bay and wall, beyond the nominal 11 mm bare deck. Overall folded depth depends on the offset hinge stack and wiring. Check the full sweep and the camera opening before cutting anything.

## Walking and stand

Each leg has two [KST X06 V6.0 servos](https://kstservos.com/collections/x-series/products/x06-v6-0-hv-micro-digital-metal-gear-glider-1-8kg-torque-servo-motor), 20 × 7 × 16.6 mm and 6 g each. Both joints rotate in one fixed vertical plane for fore-and-aft movement. Use externally supported pivots with horn clearance and a compliant sole. The rated load at 6 V is **4 N·cm**, well below stall. Default servo travel is 120°. A manual lock and disengaging linkage are needed to fold the two segments flat. Never back-drive the gearbox through 180°. The wider stance, yaw and automatic folding in the visualization illustrate the idea. Reproducing those motions under power requires a different linkage or extra actuators.

For the first load test, use 31 mm hip-to-knee and 39 mm knee-to-foot centers and a 67 mm vertical drop. With the foot 8 mm ahead, the reach is 67.48 mm and the larger knee moment arm is 13.68 mm by the law of cosines. At a provisional 55% of the 414.7 g system weight on one leg, hip torque is 1.79 N·cm and knee torque is 3.06 N·cm. The latter leaves only 24% of the rated torque for friction, mass error and motion. A wide 37 mm reach with the same load would need 8.28 N·cm at the hip. Avoid that unsupported pose.

Begin with four feet down. Any three-corner stance puts the center of a symmetric body on a support edge. Shift the body first, measure contact forces and stay within the triangle before lifting a foot. A 6 mm longitudinal shift at the nominal hip spacing gives only about 3.6 mm of margin to the diagonal. Use a support rig until static balance, foot slip, current and temperatures are measured. Direction changes and dynamic trotting need additional validation.

For a passive desk stand, use the lower short edge and two mechanically braced feet. At a nominal 60° screen angle to the desk, a mid-length mass center projects approximately 41 mm behind that edge before adding back-weight offset. Use the pair at Z +51 mm, about 31 mm from the lower edge. With the 22.5 mm rear offset, their pivots are about 35 mm behind the edge and 16 mm up. Feet 80–90 mm behind the edge need roughly 48–57 mm reach, within the 8–70 mm geometric range. Check the actual center of mass against the contact polygon, use hard stops rated for the moment, and remove servo power only once positively locked. This feature needs a physical lock design and slip test.

### Walking electronics

* [Liperior 2S 300 mAh](https://rcbattery.com/liperior-300mah-2s-65c-7-4v-lipo-battery-with-jst-plug.html) is 49.4 × 17.2 × 13.7 mm and 18.7 g. Keep a separate removable, protected cell bay away from hinge travel.
* Feed the servos from a [Pololu 6 V D36V50F6](https://www.pololu.com/product/4092) and logic from a [5 V D24V10F5](https://www.pololu.com/product/2831). Reserve 25.4 × 25.4 × 9.6 mm and 12.7 × 17.8 × 3.6 mm respectively, plus lead clearance. Check converter dropout with a partly discharged pack. Shut down on undervoltage or a jam.
* Eight servos at 0.22 A rated current require 1.76 A on the 6 V rail. A simultaneous stall would draw 4.64 A there. That can overload the battery connector. Verify the plug and wire gauge. A [JST RCY at 22 AWG](https://www.jst-mfg.com/product/pdf/eng/eRCY.pdf) is rated only 3 A. Limit battery-side current below the actual harness rating and test a safe stop on a supply with current limiting. Re-specify the pack and harness if necessary.
* A [Seeed XIAO ESP32S3](https://www.seeedstudio.com/XIAO-ESP32S3-p-5627.html) occupies 21 × 17.8 mm. It has [eight hardware PWM channels](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/ledc.html). Budget 3 g installed. Provide buffered signals, a shared reference, a physical kill switch and a timeout for lost Bluetooth commands. Wiring, firmware and the gait controller remain to be implemented.

## Detachable quad frame

Use a motor rectangle of 250 × 216 mm, centered on the phone. The diagonal is 330.4 mm. Five-inch rotors sweep 127 mm circles and the overall envelope is 377 × 343 mm. Nearest neighboring tip paths have 89 mm between them. The nominal planar distance from a disc to the shell corner is 24.9 mm. Keep the prop plane about 15 mm above the screen, and verify the entire flexed envelope including the battery strap and wiring. **Remove the battery and propellers before folding.** The hinges fold the arms. The blades are removable fixed-pitch parts. Include positive lock pins, mechanical stops, wire strain relief and landing skids below the battery.

The [EMAX motor drawing and data](https://evelta.com/content/datasheets/449-0101096015.pdf#page=5) specify Ø27.5 × 33.2 mm overall, a 13 mm M5 shaft, four M3 holes on a **16 mm diameter circle**, 120 mm leads and 33.5 g per motor excluding cables. Measure screw penetration, nut engagement, lead length and winding clearance on the purchased revision. Allow for extended wiring across the hinges.

The arm estimate is four slotted 14 × 4 mm carbon booms, each with a 120.6 mm effective span and end pads. The [4 mm blank](https://dragonplate.com/economyplate-solid-carbon-fiber-sheet-5_32-x-6-x-6) is an orthotropic laminate. Check pad nesting, stock thickness, edge distance and grain orientation before ordering. Four nominal 4.804 cm³ cut parts at 1.5 g/cm³ would weigh 28.8 g. The parts budget carries 32 g. Under a 4.90 N tip load the root moment is 0.591 N·m. An ideal 14 mm rectangular beam gives 15.8 MPa nominal bending stress and 1.2 mm deflection using an assumed 32 GPa modulus. The 10.2 mm through slot leaves two 1.9 mm webs. Assuming this 3.8 mm effective width over the entire span gives 58.4 MPa and 4.42 mm. These are sensitivity calculations. Slots, bolt bearing, interlaminar failures, impacts, lock play and fatigue need separate checks and proof loading.

### Propulsion and power

The benchmark is the [EMAX ECO II 2207 2400 KV table, page 9](https://evelta.com/content/datasheets/449-0101096015.pdf#page=9) for an HQ 5 × 4.3 × 3 propeller at a stiff 16.8 V. The [specified HQProp V1S set](https://speedyfpv.com/collections/propellers/products/hqprop-5x4-3x3-5043-5-inch-3-blade-propellers-set-2x-cw-2x-ccw-poly-carbonate?variant=44887816634582) matches size, pitch, blade count and shaft. The table does not identify the exact mold revision. Re-test the purchased set on a guarded thrust stand.

| Static force per motor | Bench current per motor | Four motors at test voltage |
| ---: | ---: | ---: |
| 300 gf | 4.4 A | 17.6 A, 296 W |
| 500 gf | 8.9 A | 35.6 A, 598 W |
| Maximum 1,490 gf | 34.5 A | 138 A, 2,318 W, prohibited with this supply |

The 500 gf point is a **short-duration design check**. A provisional 25% deduction for losses and sag leaves 1,500 gf, or 1.93 times the 778.2 g flying mass. With 10% mass overrun the ratio falls to 1.75. The maximum phone allocation at a hypothetical 1.8 ratio is 276 g. This margin is unverified. Lower pack voltage, turbulence and air density can consume it. Require measured thrust margin near the bottom of the usable voltage range before considering a free-flight test.

* [Tattu FunFly 4S 1300 mAh](https://www.northwesthobbies.com/products/tattu-funfly-4s-lipo-battery-100c-14-8v-1300mah-jst-xh-w-xt-60-connector) is 73 × 35 × 28.5 mm nominal and 149 ±20 g. Check the supplier tolerances of ±5, ±2 and ±2 mm against the cradle and allow cable exits. It holds 19.24 Wh nominal. If 75% is usable and actual hover power is 300–400 W, that implies roughly 2.2–2.9 minutes. True hover is below the first published thrust point. No runtime has been measured.
* The [AMASS XT60-F sheet](https://xonstorage.blob.core.windows.net/pdf/3652806_XT60F_link.pdf) gives 30 A rated and 60 A momentary with specified wiring. Supplying 598 W at an assumed 13.2 V under load requires 45.3 A before extra losses. Verify the actual connector pair, pack, harness, cooling and transient duration. Enforce measured limits below the weakest rating, including during corrections. Full throttle would exceed even the nominal 130 A pack label. Replace the power system if margins cannot be sustained.
* The [SpeedyBee F405 V4 and 55 A ESC](https://www.speedybee.com/speedybee-f405-v4-bls-55a-30x30-fc-esc-stack/) use a 30.5 mm square mounting grid. Reserve 48 × 46 × 23 mm plus separate capacitor and harness clearance. The [RP1 V2 receiver](https://radiomasterrc.com/products/rp1-expresslrs-2-4ghz-nano-receiver) is 13 × 11 × 3 mm and 2.2 g including antenna. Position the antenna clear of carbon and the phone. A compatible ExpressLRS transmitter is required. This is a piloted attitude-control concept without autonomous position hold.

First verify orientation, arming interlocks, current sensing, failsafe and shutdown with the props removed. Perform isolated, guarded load and vibration tests with a dummy mass and a qualified operator. Keep people clear of all rotor paths. Review [LiPo handling and charging](https://gensace.de/pages/lipo-battery-guide). Before any outdoor operation, check local rules. In the US this mass exceeds the recreational registration exemption. Review [FAA registration and Remote ID](https://www.faa.gov/uas/getting_started/register_drone).
