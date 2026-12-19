# Shadow Walker

**A first-person 3D shadow-puzzle game built with Three.js (WebGL).**
Computer Graphics course project — Ahmed Elgnainy · Fares Emad · Islam Shaaban.

You are trapped in an abandoned museum and carry the only light source: a movable lamp.
Every object casts a real-time shadow. Move, raise, lower and aim the lamp so that shadows
reveal hidden buttons, align with mechanisms and form platforms. Solve three rooms of
increasing difficulty and reach the exit before the **timer** or the **lamp battery** runs out.

---

## 1. Running the game

The game is plain HTML5 + JavaScript ES modules. Three.js is **vendored** in `vendor/three/`,
so there is nothing to download and it runs offline. Browsers block ES modules on `file://`
URLs, so serve the folder over HTTP:

**Windows, easiest:** double-click **`start-windows.bat`**. It needs no Node.js or Python
(it uses PowerShell, which every Windows PC has) and opens the game in your browser.
Keep the black window open while playing.

```bash
# Option A — Node.js (zero dependencies, no npm install needed)
npm start                 # → http://localhost:8080

# Option B — Python
python -m http.server 8080

# Option C — VS Code "Live Server", or GitHub Pages (see docs/GITHUB.md)
```

If `npm` is "not recognized", Node.js isn't installed: use `start-windows.bat` or Option B.

Open **http://localhost:8080** in a desktop browser with WebGL 2 (Chrome, Edge, Firefox, Safari 15+),
click **Start Game**, and click into the window to capture the mouse.

**GitHub Pages:** push the repository and enable Pages on the root of the `main` branch — no build step.

## 2. Controls

| Input | Action |
|---|---|
| **W A S D** · **Shift** | Move · sprint |
| **Space** | Jump (≈1 m high; in Room 3 you can hop between shadow platforms) |
| **Mouse** | Look around (Pointer Lock) |
| **Left click on a lamp** | Pick it up (carry it) |
| **Left click while carrying** | Place the lamp on the floor point under the crosshair |
| **Left click on the floor** | Slide the *selected* placed lamp to that point (click-to-reposition) |
| **Right mouse drag** | Drag the selected placed lamp across the floor |
| **R / F** or **mouse wheel** | Raise / lower the lamp |
| **Arrow keys** | Rotate (yaw) / tilt (pitch) the beam of a placed lamp |
| **T** | Aim the selected lamp at the crosshair point |
| **C** | Cycle light colour: white → red → cyan |
| **L** | Switch the selected lamp on / off (saves battery) |
| **G** | Grab / drop the lamp |
| **Tab** | Select the next lamp (Room 3 has two) |
| **V** | Show the beam-cone guide |
| **E** | Interact (buttons, lever, battery cells, the final seal) |
| **H** | Help panel; press again for progressively stronger hints |
| **I** | Debug overlay: live model, view and projection matrices |
| **K** | Shadow-map view: the scene as the spotlight's shadow camera sees it |
| **M** | Mute |
| **Esc / P** | Pause menu (Resume · Restart · Instructions · Settings · Quit) |

A carried lamp points where you look. Placed lamps keep their own position, height and direction.
The HUD lamp widget (bottom right) shows the selected lamp's height, yaw, tilt, colour and on/off
state; a ground ring and arrow in the world mark its position and direction.

## 3. The three rooms

| Room | Mechanic | Solve condition (checked with the real shadow geometry) |
|---|---|---|
| **1 · The Pillar** (easy) | Lamp **height** controls shadow **length** | The *tip* of the pillar's shadow must land on a floor mark: the mark is in the pillar's shadow while a point just beyond it is lit, held for 0.8 s. A button then rises from the floor → **E** → exit door opens. Too high: shadow too short. Too low: it overshoots. |
| **2 · The Rotating Ring** (medium) | A brass ring rotates continuously; its shadow on a screen is a full circle only for an instant | When **E** is pressed on the lever, the ring must be in the beam, its whole shadow on the screen, and `|ringNormal · dir(lamp→ring)| ≥ 0.966` (Normal). Early or late pulls fail and cost score. |
| **3 · The Pendulum Crossing** (hard) | Two chasms whose floor is solid **only inside a cast shadow**; four pendulums with different patterns; **two independently controlled lamps** | A chasm point is walkable when a beam covers it and every lamp covering it is blocked by a pendulum. Lamp 1 (yours) lights chasm A from the entry ledge, Lamp 2 (bolted to the island, remote-controlled with Tab) lights chasm B. The exit seal opens only under **red** light. |

In Room 3 the two lamps also **interfere**: Lamp 1's beam reaches into chasm B and washes
out its shadows, so after crossing chasm A the player switches Lamp 1 off remotely (Tab → L).

Full puzzle documentation: [`docs/PUZZLES.md`](docs/PUZZLES.md).

| | |
|---|---|
| ![Room 1](docs/images/room1_solved.png) | ![Room 2](docs/images/room2_circle.png) |
| ![Room 3](docs/images/room3_platforms.png) | ![Seal](docs/images/room3_seal.png) |

## 4. Game systems

- **Timer** — 12 min on Normal (15 Easy / 9 Hard). Zero → Game Over. Falling into a chasm costs 10 s.
- **Lamp battery** — drains 0.2 %/s per lit lamp (Normal). Below 20 %: warning, flicker and dimming.
  At 0 % the lamps die and after 4 s of darkness → Game Over. Battery cells (+20–30 %) hide in each room — one only appears under red light.
- **Score** — base 5000 + time left × 8 + battery % × 15 + 1000 per room − 12 per move − 250 per mistimed lever pull − 300 per fall. Grades S–D; best score is saved in `localStorage`.
- **Colored light** — red and cyan beams reveal hidden glyphs (hints, a battery stash, the exit seal), rendered per-pixel by a custom shader.
- **Audio** — all sound effects and the ambient music are synthesised with the Web Audio API (no audio files).
- **Settings** — shadow quality (Low/Medium/High), PCF soft shadows on/off, Phong vs PBR shading, mouse sensitivity, volumes, FPS counter.

## 5. Computer-graphics concepts (where to find them)

| Concept | Implementation |
|---|---|
| Translation | Lamp root `T(x,0,z)` (`objects/Lamp.js`), carried-lamp following, door/pillar placement |
| Rotation | Ring spin `Ry(θ(t))` (`RotatingRing.js`), pendulum axis-angle quaternions (`Pendulum.js`), spotlight yaw/pitch `Ry·Rx`, door hinge |
| Scaling | Unit cylinder scaled into the pillar shaft and the telescoping lamp pole; unit torus scaled into the ring; unit disc/box scaled into pendulum bobs; pendulum rods |
| Model matrices | Scene-graph hierarchy (`Object3D.matrixWorld`), e.g. lamp `T·S` pole and `T·Ry·Rx` head — shown live in the **I** overlay |
| View matrix | `camera.matrixWorldInverse` rebuilt from yaw/pitch each frame (`CameraController.js`) |
| Projection matrix | `PerspectiveCamera(72°, aspect, 0.05, 120)`, rebuilt on resize |
| Real-time lighting | Spot + point light per lamp; Phong (ambient + diffuse N·L + specular (R·V)^n) via `MeshPhongMaterial`, switchable to PBR |
| Shadow mapping | Spot (perspective shadow camera, 2048²) and point (cube map) shadows; **K** shows the light's view; bias / normal bias tuned |
| Soft shadows (PCF) | `PCFShadowMap` with `shadow.radius` (Vogel-disk PCF), toggle in Settings |
| Custom shaders | `ShaderMaterial` for colour-revealed glyphs; `onBeforeCompile` patch of the Phong shader for the shadow-platform floor |

Details: [`docs/REPORT.md`](docs/REPORT.md).

## 6. Project structure

```
shadow-walker/
├── index.html            UI markup + import map (three → vendor/three)
├── style.css             UI styles
├── server.js             zero-dependency static server (npm start)
├── start-windows.bat/.ps1  double-click launcher for Windows (no installs)
├── package.json
├── src/
│   ├── main.js           entry point (WebGL check, boot)
│   ├── Game.js           state machine, main loop, room transitions, settings
│   ├── Player.js         first-person walker, ground support / falling          [Ahmed]
│   ├── CameraController.js  pointer-lock camera, view/projection matrices      [Ahmed]
│   ├── InputController.js   keyboard & mouse state                            [Ahmed]
│   ├── LampController.js    carry / place / drag / height / aim / select      [Ahmed]
│   ├── CollisionSystem.js   circle-vs-box/circle collision on the floor plane [Ahmed]
│   ├── LightingSystem.js    shadow-map config, quality presets, PCF, ambient  [Fares]
│   ├── ShadowSystem.js      shadow queries for gameplay + reveal/phantom shaders [Fares]
│   ├── MaterialLibrary.js   Phong + PBR materials (stone, wood, metal, …)     [Fares]
│   ├── GameUI.js            menus, HUD, lamp widget, overlays                 [Islam]
│   ├── Timer.js · BatterySystem.js · ScoreSystem.js · AudioSystem.js
│   ├── rooms/   BaseRoom.js · Room1.js · Room2.js · Room3.js                 [Islam]
│   ├── objects/ Lamp.js · Pillar.js · RotatingRing.js · Pendulum.js · Door.js · Switch.js · HiddenSymbol.js · BatteryCell.js
│   └── utils/   helpers.js · textures.js (procedural canvas textures)         [Fares]
├── vendor/three/         three.js r187 (MIT) — three.module.js + three.core.js
├── assets/               textures/, sounds/, models/ — see assets/README.md (all procedural)
├── tests/                automated playthrough (Playwright) + crossing solver
└── docs/                 REPORT.pdf, contribution sheet, GitHub guide, puzzle docs,
                          demo video plan, presentation outline, requirements checklist
```

## 7. Automated tests

`tests/run-tests.py` plays the whole game in headless Chrome through the game's own input layer
(simulated keys and mouse events): movement, mouse look, wall/pillar/door collision, lamp placing,
dragging, height, aim, colour; Room 1 at wrong heights (must NOT trigger) and the right height;
Room 2 mistimed and well-timed lever pulls; Room 3 unprepared (no path) and prepared crossings
(a solver computes a timed route using the game's own shadow-platform test, then the player
follows it under the real physics), falling, the red-light seal, victory, score, timer/battery
game-overs, pause, restart.

```bash
npm start                                   # terminal 1
pip install playwright pillow               # terminal 2
python3 tests/run-tests.py http://localhost:8080/ /path/to/chrome
#   e.g. /usr/bin/google-chrome, or "C:/Program Files/Google/Chrome/Application/chrome.exe"
python3 tests/capture-screenshots.py        # regenerates docs/images/
```

Latest run: **53 / 53 checks passed** (see `docs/test-results.json`). Software-rendered
headless Chrome runs at only a few FPS, so the full run takes ~10 minutes; on a real GPU the
game runs at full frame rate.

## 8. Credits & licence

Code: MIT. Three.js © three.js authors (MIT, `vendor/three/LICENSE`).
All textures, sounds and music are generated procedurally at run time — no third-party assets.
