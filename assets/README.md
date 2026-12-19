# Assets

Shadow Walker ships **no binary assets** — everything is generated at run time so the
project stays small, runs offline and has no licensing issues:

| Folder | What the game uses instead | Source |
|---|---|---|
| `textures/` | Stone blocks, wooden planks, brushed metal, marble, plaster and door panels painted on `<canvas>` with a seeded random generator, plus matching bump maps | `src/utils/textures.js` |
| `sounds/` | Footsteps, clicks, door rumble, chimes, warnings and the ambient music (drone pad + music-box notes) synthesised with the Web Audio API | `src/AudioSystem.js` |
| `models/` | All geometry is built from Three.js primitives (Box, Cylinder, Torus, Sphere, Cone, Ring, TorusKnot) with transforms | `src/objects/*`, `src/rooms/*` |

`tools/export-textures.html` renders every procedural texture so it can be saved as PNG
(e.g. for the report). The folders are kept so the team can drop in free assets
(CC0, e.g. ambientCG / Poly Haven / freesound) later without changing the structure.
