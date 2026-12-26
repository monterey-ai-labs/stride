# stride, a phone case that walks

A slim iPhone case with two swappable attachments: four folding legs for walking and standing, or four rotors for flight. Turn it around in 3D and try each one.

**[Open it](https://opentoken-projects.vercel.app/stride/)** · **[On OpenToken](https://opentoken2.vercel.app/p/stride)**

Want to change something? Fork it and open a pull request. If it works in the browser, it merges by itself and is live a couple of minutes later. More in [AGENTS.md](AGENTS.md).

This is the 3D model from the post, its CAD files and its parts list. It’s a design study. The movement is an animation, and nothing here has been built, flown or tested on hardware. Never fly a phone in this case.

## Where things are

Plain JavaScript modules and three.js. No build step.

| | |
|---|---|
| `model.js` | the phone, the walking legs and the flight frame, in millimetres |
| `viewer.js` | how it walks, folds and flies |
| `studio.js` | lights, shadows, camera and buttons |
| `cad/` | STEP and STL files, the parts list with prices, and engineering notes. Start with [cad/README.md](cad/README.md) |
| `stride-*.webp` | pictures of the model, shown when a browser can’t do 3D |
| `tools/stridefilm/` | the Blender scripts behind the Stride and Pico films. The two rigged models aren’t included |

## Sources

The code and CAD are MIT.

- `lib/`: [three.js](https://threejs.org) r187, MIT, with its rounded box, room lighting and orbit controls.
- The phone’s size comes from Apple’s published accessory drawings. Not affiliated with Apple. Part makers and prices are linked in `cad/Parts.csv`.
