# Stride for iPhone 15 Pro Max

Open stride-walk.step for a planted pose and stride-fly.step for the flight frame. They share the same bumper and four-hole pattern. Fit one module at a time. The translucent-equivalent blue solids represent occupied spaces. Each large blue disk marks a 127 mm swept propeller zone. Minimum plan-view separation is 89 mm between those zones and 24.9 mm from the phone footprint. The reserve excludes flex, cables and manufacturing tolerances.

The CAD iteration lowers the walking pivots to 22.5 mm below the phone midplane to clear the carrier. The visual demo shows an earlier slim pose. Servo splines, brackets, catches, through-load phone restraint, cable routing, landing gear and guards require design and measurement. The four 16 mm pitch-circle holes are a motor interface study. The securing system and carbon cutouts require strength and deflection tests. No thrust, runtime, electronics, controls or motion have been tested on hardware. Never support a flying phone with this bumper.

## Fit study

All dimensions are millimetres. In CAD, X points right, Y points toward the top edge of the phone and Z points toward the viewer. Open the assembly STEP in a mechanical CAD editor. Individual STEP solids and tessellated STL parts are supplied for fit review. Only the static positions shown have been checked for solid intersections. The checks exclude omitted items and all dynamic loads.

The shared 81 × 164 × 11.5 mm bumper has a 1.4 mm rear web, four 2.3 mm clearances on a 50 × 48 mm grid and access to the buttons, USB-C port, speaker and camera island. Corner shape, material compliance, isolation, manufacturing clearance and camera field of view are provisional. The nominal 76.73 × 159.86 × 8.25 mm envelope comes from [Apple’s mechanical drawing](https://developer.apple.com/download/files/accessories/dimensional-drawings/iphone-15-pro-max.pdf). It omits local glass curvature. Verify with physical gauges before considering any device fit.

Read the project engineering notes for load assumptions, sources, and the next tests. Parts.csv lists line totals. The estimates exclude the phone. To regenerate the shared studies from the root of this download, install cadquery 2.6.1 under Python 3.12 and run `python tools/phone-cad/build.py`. Results go into .local/phone-cad.
