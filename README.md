# Vastukala (वास्तुकला) — see your home before it’s built

A 2BHK flat in three interior styles.

Path-traced Blender (Cycles) renders of a 478 sq ft 2BHK flat, built to the room sizes on the builder's plan, in three interior styles:

- **Indo-traditional** — teak and sheesham, brass, jhula swing, pooja unit, jaali screens, toran and rangoli at the door
- **Minimal** — light oak, linen, sage, oak flooring, hidden cove lighting
- **Modern luxury** — statuario marble, smoked walnut, emerald velvet, brushed gold, layered lighting

Every room is covered (living, dining, both bedrooms, kitchen, bathroom, passage) plus the main door from the lobby with a video doorbell, CCTV dome and digital lock.

## Pages

- `index.html` — renders by style and room, with a side-by-side style comparison
- `tour.html` — 360° panoramas (`#style/room`, e.g. `tour.html#trad/living`)
- `model.html` — simplified interactive layout model (three.js)

## Rebuilding the renders

The scene is generated entirely from code in `blender/` (no downloaded assets):

```sh
blender -b --factory-startup -P blender/build.py -- --style=lux --shots=living,kitchen,pano_living --samples=150 --out=blender/out
blender/render_all.sh /path/to/blender   # every still + panorama for all styles
```

`blender/lib.py` has the geometry and procedural-material helpers, `blender/styles.py` the three material kits, `blender/build.py` the flat, furniture, lighting and cameras.
