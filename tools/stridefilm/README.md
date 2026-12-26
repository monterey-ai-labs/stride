# Stride and Pico concept films

Both demonstrations are 3D animations. The moving parts use the same joint hierarchies as the case models. Mechanical range, payload, balance and flight performance still need physical testing.

Stride lasts 12 seconds. Each foot uses a two-link inverse kinematics solve while walking. The back pair stays planted as the phone rises, and the upper pair folds away. The cut to the lakeshore shows a separate flight module with the walking assembly removed. The moving propellers blend into annular shutter blur as the motors accelerate. No live propeller was operated.

Pico lasts 5.5 seconds. The two feet alternate support during the walk. The phone rocks into a greeting while the shoulder and elbow articulate independently. The eye meshes blink. Both films use original synthesized music and sound effects.

## Assets

[Poly Haven](https://polyhaven.com/license) supplies the following CC0 assets.

- Stride uses [Art Studio](https://polyhaven.com/a/art_studio), [Natural Walnut Veneer](https://polyhaven.com/a/natural_walnut_veneer), [Binder Notebook](https://polyhaven.com/a/binder_notebook), [Lakeside Sunrise](https://polyhaven.com/a/lakeside_sunrise) and [Rough Concrete](https://polyhaven.com/a/rough_concrete).
- Pico uses [Lythwood Lounge](https://polyhaven.com/a/lythwood_lounge), [White Maple Veneer](https://polyhaven.com/a/white_maple_veneer) and [Rubber Duck Toy](https://polyhaven.com/a/rubber_duck_toy).
- Both desks include [Potted Plant 02](https://polyhaven.com/a/potted_plant_02).

## Rendering

Run from the root of this repo on Apple Silicon with Blender 5.3, FFmpeg, Python, NumPy, SciPy and OpenCV. The two rigs aren’t in this repo. Export them from your own Blender models and place them in `.local/stridefilm/phone.glb` and `.local/stridefilm/pico.glb` before rendering. The GLBs contain the lock screen and both case modules, or Pico's eyes and articulated limbs.

```sh
mkdir -p .local/stridefilm
python3 tools/stridefilm/sets.py
blender=/Applications/Blender.app/Contents/MacOS/Blender
SHOT=a W=1280 SPP=7 FRAMES=1-84 "$blender" -b -P tools/stridefilm/film.py
SHOT=b W=1152 SPP=5 FRAMES=85-168 "$blender" -b -P tools/stridefilm/film.py
SHOT=c W=1152 SPP=5 FRAMES=169-288 "$blender" -b -P tools/stridefilm/film.py
SHOT=p W=1152 SPP=6 FRAMES=1-132 OUT=pico "$blender" -b -P tools/stridefilm/film.py
for title in stride pico; do
  python3 tools/stridefilm/score.py "$title"
  python3 tools/stridefilm/finish.py "$title"
  sh tools/stridefilm/encode.sh "$title"
done
sh tools/stridefilm/posters.sh
```
