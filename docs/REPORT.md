---
title: "Shadow Walker"
subtitle: "Project Report — a first-person 3D shadow-puzzle game in Three.js / WebGL"
author: "Ahmed Elgnainy (320240170) · Fares Emad (320240177) · Islam Shaaban (320240196)"
date: "Computer Graphics Course Project"
---

# 1. Game Title & Team Members

**Game title:** Shadow Walker — a first-person 3D shadow-puzzle game.

| Member | Student ID | Role |
|---|---|---|
| Ahmed Elgnainy | 320240170 | Camera, player movement, mouse & keyboard input, lamp dragging and interaction |
| Fares Emad | 320240177 | Lamp lights, shadow mapping, materials & textures, specular shading, shaders |
| Islam Shaaban | 320240196 | Room design, pendulum & ring animations, doors, timer, game UI |

The full breakdown of who built which files is in Section 7 and in the separate team
contribution sheet (`docs/CONTRIBUTION_SHEET.md`).

# 2. Tools & Frameworks Used

| Area | Tool / framework |
|---|---|
| Graphics framework | **Three.js r187** on **WebGL 2** (vendored in `vendor/three/`, no CDN needed) |
| Languages | JavaScript (ES modules), HTML5, CSS3, GLSL (custom shaders) |
| Shadows | Three.js shadow maps: perspective depth map for spot lights, cube depth map for point lights; PCF filtering |
| Textures | Procedural textures painted on HTML `<canvas>` at start-up (no image files) |
| Audio | Web Audio API: sound effects and music synthesised in code |
| Local server | `server.js` (zero-dependency Node.js), or `python -m http.server` |
| Testing | Playwright + headless Chrome: automated playthrough, 53 checks |
| Version control / hosting | Git + GitHub; GitHub Pages for the playable demo |
| Editor | Visual Studio Code |

No game engine is used: input, camera, collision, lamp interaction, puzzles and UI are all
written on top of the Three.js scene graph.

# 3. Game Overview & Story / Objective

**Story.** The city museum closed decades ago. One night you wake up inside it: the doors
are sealed and the halls are pitch black. You hold the only light source left — an old
brass lamp on a telescoping stand. The museum's builder hid its exits behind riddles of
light and shadow, and the lamp's battery is fading.

**Objective.** Solve three rooms of increasing difficulty and walk out of the final exit
**before the countdown timer or the lamp battery runs out**. Every object casts a real-time
shadow; the puzzles are solved by moving, raising, lowering and aiming the lamp so the
shadows fall in the right place.

| Room | Difficulty | Puzzle |
|---|---|---|
| 1 · The Pillar | Easy (tutorial) | Lamp height controls shadow length. The *tip* of the pillar's shadow must land on a floor mark; then a button rises from the floor and E opens the door. |
| 2 · The Rotating Ring | Medium | A brass ring rotates continuously. Its shadow on a screen is a full circle only for about a second; the lever must be pulled at exactly that moment. |
| 3 · The Pendulum Crossing | Hard | Over two chasms only cast shadow is solid. With two lamps and four swinging pendulums, the player creates moving shadow platforms and crosses on them, jumping over small gaps. The exit seal opens only under red light. |

**Game mechanics.** A countdown timer (12 min on Normal); a lamp battery that drains while
lamps are on (with a low-battery warning, flicker and dimming, and Game Over when empty);
battery cells to collect; falling into a chasm costs 10 s; a final **score** based on time
left, battery left, rooms solved, number of lamp moves, mistimed lever pulls and falls
(graded S–D, best score saved). There is a main menu, an instructions screen, settings, a
pause menu with resume/restart, a HUD and victory / game-over screens.

**User interaction** (the brief requires at least three types): keyboard movement (WASD),
jumping (Space),
mouse look (Pointer Lock), mouse clicks (pick up / place / move the lamp), right-mouse
dragging, keys for lamp height, aim, colour and power, and E to activate buttons, levers,
battery cells and the exit seal.

# 4. Graphics Techniques Used

## 4.1 Lighting

**Light sources.** Each lamp carries a **SpotLight** (half-angle 0.62 rad, penumbra 0.35,
range 26 m, decay 1.7) — the beam that casts all gameplay shadows — and a short-range
**PointLight** for the lantern's glow. A very dim hemisphere light acts as moonlight
ambient, plus exponential fog and ACES tone mapping.

**Phong shading (diffuse + specular).** Materials use `MeshPhongMaterial`, i.e. the Phong
reflection model evaluated per pixel:

```
I = ka·Ia + Σ lights [ kd·(N·L)·IL + ks·(R·V)^n·IL ] · attenuation · shadow
```

The **diffuse** term depends on the angle between the surface normal N and the light
direction L; the **specular** term on the angle between the reflected ray R and the view
direction V, sharpened by the shininess n. Each surface has its own values:

| Surface | Specular | Shininess | Look |
|---|---|---|---|
| Stone walls | 0.04 | 4 | matte, strong bump relief |
| Wooden floor | warm 0.16 | 22 | varnish sheen |
| Marble pillar | 0.27 | 45 | broad soft highlight |
| Brass ring | warm 1.0 | 120 | tight bright highlight |
| Iron pendulums | 0.73 | 80 | metallic |
| Doors | 0.13 | 18 | lacquered wood |
| Switches | coloured | 70 | emissive glow |

A Settings option swaps every material live to a physically based `MeshStandardMaterial`
twin (roughness / metalness) to compare the two lighting models.

**Shadow mapping.** For each shadow-casting light, Three.js renders the scene's depth from
the light into a shadow map; when shading a pixel it is transformed into the light's clip
space and compared with the stored depth — farther means in shadow. Because the depth pass
is re-rendered from the current lamp transform every frame, moving the lamp moves every
shadow immediately. Settings: 2048² spot maps, near 0.15 / far 26 m, bias −0.0004 and
normal bias 0.02 against acne; the lamp's own meshes cast no shadow. **Soft shadows (PCF)**:
five jittered depth comparisons per pixel on a Vogel disk (radius 3.5 texels) are averaged
for soft edges; a setting toggles hard shadows for comparison. The **K** key shows the
scene from the spotlight's shadow camera (Figure 2).

**Shadows as game logic.** The puzzle code asks the same question on the CPU: is the point
inside the spotlight cone (same angle, penumbra and range) and does a ray from the point to
the lamp hit a shadow-casting mesh first? The answer — *dark*, *lit* or *shadow* plus the
object casting it — decides every puzzle, so what the player sees is what the game checks.

## 4.2 Camera Transformations (Model / View / Projection)

**Model matrices — translate, rotate, scale.** Every object's world matrix is the product
of its parents' matrices and its own T·R·S, and the game uses all three:

* **Translation:** the lamp root `T(x, 0, z)`; the carried lamp follows the camera; doors,
  pillars and pendulum pivots are translated into place.
* **Rotation:** the ring spins `Ry(ωt)`; pendulums rotate with axis–angle quaternions
  `θ(t) = A·sin(ωt + φ)`, or around a cone; the spotlight head is `Ry(yaw)·Rx(pitch)`;
  doors rotate about a hinge pivot.
* **Scaling:** unit primitives are scaled at run time — the pillar shaft (unit cylinder →
  `S(0.45, 1.84, 0.45)`), the telescoping lamp pole (`S(1, h, 1)`), the ring (unit torus),
  pendulum rods and plates.

The lamp shows the whole hierarchy:

```
root:   T(x, 0, z)
 ├ pole:      S(1, h, 1)            telescoping stand
 └ headPivot: T(0, h, 0) · Ry(yaw)
      └ tiltPivot: Rx(pitch)        lantern + spotlight
```

**View matrix.** The first-person camera stores yaw and pitch from the mouse. Each frame they
become a quaternion (Euler order YXZ, so the horizon never rolls); the camera world matrix
is `T(eye)·R(yaw, pitch)` and the **view matrix** is its inverse,
`camera.matrixWorldInverse`. Pitch is clamped to ±83°.

**Projection matrix.** `PerspectiveCamera(72°, aspect, 0.05, 120)` builds the perspective
frustum matrix, rebuilt on window resize. Spotlights reuse the same idea: their shadow
camera is a perspective camera matching the cone.

The **I** key shows all of these matrices live (Figure 2).

## 4.3 Texture Mapping

All textures are generated procedurally at start-up on HTML canvases with a seeded random
generator, so the project needs no image files: staggered **stone blocks** with mortar,
**wooden planks** with grain and gaps, **brushed metal** with tarnish, veined **marble**,
**plaster**, and panelled **door** wood. Each colour map has a matching grayscale **bump
map** that perturbs the shading normal, so the lamp light rakes across the relief.

UV coordinates are scaled to world size (`worldBox`, `worldPlane` in `utils/helpers.js`),
so walls of different sizes keep the same texel density instead of stretching, and textures
use repeat wrapping with anisotropic filtering. Text on the museum plaques is also a canvas
texture on a Phong material, so plaques are only readable when the lamp lights them.

## 4.4 Shaders

Two custom GLSL shaders build on the lighting:

* **Hidden glyphs (coloured light).** A `ShaderMaterial` receives the lamps' positions,
  directions, colours and power as uniforms. Per pixel it computes whether a lamp of the
  *matching colour* shines on it (same cone formula) and only then glows. Red and cyan beams
  reveal hints, a hidden battery and the final exit seal. Its vertex shader explicitly
  applies `projectionMatrix · viewMatrix · modelMatrix`.
* **Shadow-platform floor (Room 3).** A `MeshPhongMaterial` patched with `onBeforeCompile`.
  After the lighting loop (where the shadow maps have already darkened the direct light),
  the shader computes the light the pixel *would* receive without shadows. Pixels inside a
  beam that receive much less are in shadow and are drawn as obsidian tiles with glowing
  seams — exactly the walkable area. Lit pixels show light dissolving into mist; unlit ones
  are black abyss. An overhead render matched the CPU platform map cell for cell.

A third small shader draws the **K** debug view as linearised depth from the light.

## 4.5 Animations

All animation is time-based (delta time or an absolute clock), so it runs the same at any
frame rate:

* **Rotating ring** — turns 22.5°/s about the vertical axis; stops and turns gold when solved.
* **Swinging pendulums** — four patterns: sideways, along the path, conical (circular) and
  diagonal; frequency `ω = √(g/L)·k` from real pendulum physics, each with its own phase.
* **Doors** — hinged rotation eased with a cubic curve over 1.6 s; they open when a puzzle
  is solved and close behind the player.
* **Lamp movement** — position, height, yaw and pitch glide toward their targets with
  exponential damping, so shadows slide smoothly; the pole visibly telescopes.
* **Rising button pedestal** (Room 1), **lever pull** (Room 2), floating battery cells,
  dust motes, head-bob while walking, low-battery flicker.
* **Physics-like effects** — jumping (initial speed 5.2 m/s, gravity 14 m/s², ≈1 m apex,
  reduced air control), falling into a chasm with gravity, collision against walls, pillar
  and closed doors.
* **Transitions** — fade and room title card between rooms.

# 5. Screenshots of the Game

<div class="shots">
<figure><img src="images/menu.png"><figcaption>Figure 1 — Main menu.</figcaption></figure>
<figure><img src="images/debug_matrices_depth.png"><figcaption>Figure 2 — Live model/view/projection matrices (I) and the light's depth view (K).</figcaption></figure>
<figure><img src="images/room1_too_long.png"><figcaption>Figure 3 — Room 1: lamp too low, the shadow runs past the mark.</figcaption></figure>
<figure><img src="images/room1_solved.png"><figcaption>Figure 4 — Room 1: shadow tip on the mark; the button pedestal rises.</figcaption></figure>
<figure><img src="images/room2_ellipse.png"><figcaption>Figure 5 — Room 2: ring nearly edge-on — a thin elliptical shadow.</figcaption></figure>
<figure><img src="images/room2_circle.png"><figcaption>Figure 6 — Room 2: the moment the shadow is a full circle.</figcaption></figure>
<figure><img src="images/red_symbol.png"><figcaption>Figure 7 — A red beam reveals a rule written in hidden ink.</figcaption></figure>
<figure><img src="images/room3_platforms.png"><figcaption>Figure 8 — Room 3: obsidian tiles appear where pendulum shadows fall.</figcaption></figure>
<figure><img src="images/room3_chasmB.png"><figcaption>Figure 9 — Room 3: Lamp 2 casts the platforms over the second chasm.</figcaption></figure>
<figure><img src="images/room3_seal.png"><figcaption>Figure 10 — The exit seal glows only under red light.</figcaption></figure>
</div>

# 6. How to Run the Game

**Requirements:** a desktop browser with WebGL 2 (Chrome, Edge, Firefox or Safari 15+).
The game files must be served over HTTP — opening `index.html` by double-clicking does not
work, because browsers block JavaScript modules loaded from `file://`.

**Option A — Node.js** (if `npm` is "not recognized", Node isn't installed — use Option C):

```
cd shadow-walker
npm start
```

**Option B — Python:**

```
cd shadow-walker
python -m http.server 8080
```

**Option C — Windows without Node or Python:** double-click **`start-windows.bat`** in the
project folder. It uses PowerShell, which every Windows PC has, and opens the game in the
browser. (VS Code's Live Server extension also works.)

**Option D — online:** the GitHub Pages link of the repository (no install at all).

Then open **http://localhost:8080**, choose a difficulty, click **Start Game** and click
into the window to capture the mouse.

**Controls**

| Input | Action |
|---|---|
| W A S D · Shift · Space | Move · sprint · jump |
| Mouse | Look around |
| Left click on lamp / on floor | Pick up lamp / place it, or move the selected lamp there |
| Right-mouse drag | Drag the selected lamp |
| R / F · mouse wheel | Raise / lower the lamp |
| Arrow keys · T | Turn / tilt the beam · aim at the crosshair |
| C · L · Tab | Light colour · lamp on/off · switch lamp |
| E | Interact (buttons, lever, batteries, seal) |
| H · Esc | Hints · pause menu |
| I · K | Matrix overlay · light depth view |

# 7. Division of Work Among Team Members

The code is split into modules so each member's work is clearly separated:

| Member | Responsibilities | Main files |
|---|---|---|
| **Ahmed Elgnainy** | First-person camera and Pointer Lock; view/projection matrices; WASD movement, sprint, head-bob; keyboard and mouse input; collision with walls, pillar and doors; lamp carrying, click-to-place, click-to-move, right-drag, height and aim controls; move counting | `CameraController.js`, `Player.js`, `InputController.js`, `CollisionSystem.js`, `LampController.js` |
| **Fares Emad** | Lamp spot and point lights; shadow-map configuration, bias, quality presets, PCF soft shadows; Phong and PBR materials; procedural textures and bump maps; specular tuning; CPU shadow queries; hidden-glyph and shadow-platform shaders; light depth view | `LightingSystem.js`, `ShadowSystem.js`, `MaterialLibrary.js`, `utils/textures.js`, `objects/Lamp.js`, `objects/HiddenSymbol.js` |
| **Islam Shaaban** | Museum room design and the three puzzles; rotating ring and pendulum animations; doors, button and lever; timer, battery and score; menus, HUD, lamp widget, transitions; audio | `rooms/*.js`, `objects/RotatingRing.js`, `Pendulum.js`, `Door.js`, `Switch.js`, `Pillar.js`, `BatteryCell.js`, `Timer.js`, `BatterySystem.js`, `ScoreSystem.js`, `GameUI.js`, `AudioSystem.js`, `index.html`, `style.css` |
| **Shared** | Game loop and state machine, integration, testing, report, demo video, presentation | `Game.js`, `main.js`, `tests/`, `docs/` |

Each member commits their own modules to the shared GitHub repository (see
`docs/GITHUB.md`), and the signed team contribution sheet is in
`docs/CONTRIBUTION_SHEET.md`.

# Appendix A — Testing and Bugs Fixed

`tests/run-tests.py` plays the whole game in headless Chrome through the game's own input
layer. The final run passed **53/53 checks**: start without errors, movement, mouse look,
collision, every lamp control, real-time shadow updates (about 12 % of pixels change when the
lamp moves), all three rooms solved under real conditions, the "wrong" attempts that must
*not* solve them (lamp too high or too low, mistimed lever pull, unprepared chasm),
falling, the red-light seal, victory and score, timer and battery game-overs, pause and
restart.

For Room 3 a brute-force solver uses the game's own platform test to prove the chasms are
crossable with a deliberate lamp set-up, impossible without one, and that the player
usually has to wait 2–6 s for the right swing. The tests found and fixed four real bugs:

* Room 1 solved itself at spawn (the carried lamp's shadow was infinitely long) → redesigned
  around the shadow's tip.
* Room 2 was unsolvable from the hinted spot (shadow taller than the screen) → screen enlarged.
* The shadow-floor shader showed platforms the physics didn't → it now compares with the
  expected unshadowed light.
* One fall could cost three penalties → falls are now counted once.

# Appendix B — Performance, Limitations and Conclusion

**Performance.** Only the current room and its neighbours are drawn (and rendered into
shadow maps); geometries and materials are reused; shadow cameras are clipped to the light
range; pixel ratio is capped at 1.5. Medium quality uses one 2048² shadow map per lamp and
skips the six-pass point-light cube shadows (enabled on High). An FPS counter in Settings
checks the 30–60 FPS target on the presentation laptop.

**Limitations.** The CPU shadow test samples rays while the GPU uses filtered depth maps, so
at soft edges they can differ by a few centimetres — Room 3 allows 0.3 s on void before a
fall. The jump is a simple vertical arc: there is no climbing onto objects. Textures are procedural rather than photographic.

**Conclusion.** Shadow Walker turns the course's graphics pipeline into gameplay:
transformations drive every moving part, the model, view and projection matrices are
visible live, Phong lighting shapes every material, and each puzzle is solved by reasoning
about where light goes — with the game checking the same geometry the GPU draws.
