# Shadow Walker — Puzzle Mechanics

All three puzzles are decided by **the same geometry that draws the shadows**. The
renderer draws shadows with shadow maps; the puzzle code asks the equivalent question on
the CPU with `ShadowSystem.classify(point, lamp)`:

1. **Beam test** — the spotlight's cone attenuation at the point,
   `smoothstep(cos(angle), cos(angle·(1−penumbra)), dot(normalize(P−L), beamDir))`, must be
   above a small threshold, and the point must be within range.
2. **Occlusion test** — a ray is cast from the point toward the lamp. If it hits a
   shadow-casting mesh before reaching the lamp, the point is **in shadow**, and we know
   *which* object casts it (the pillar, a pendulum…).

Result: `dark` (outside the beam), `lit`, or `shadow` (+ occluder). There are no hidden
trigger volumes: if the player can see the shadow in the right place, the puzzle is solved,
and vice versa.

---

## Room 1 — The Pillar (tutorial, easy)

**Environment:** a marble pillar (2.2 m), a floor mark near the far wall, a sealed exit
door, a hint plaque, a hidden battery cell (red light), a cyan hint glyph.

**Concept taught:** for a lamp at height *h* and horizontal distance *d* from a pillar of
height *p* (h > p), the shadow length on the floor is

```
s = p · d / (h − p)
```

— lowering the lamp lengthens the shadow; below the pillar top the shadow is infinite.

**Solve condition** (`Room1.update`): three probe points lie on the line pillar → mark:

| Probe | Must be |
|---|---|
| 0.30 m before the mark centre | in the **pillar's** shadow |
| mark centre (+0.05 m) | in the **pillar's** shadow |
| 1.15 m beyond the mark centre | **lit** by the beam |

i.e. the *tip* of the shadow must land on the mark. Held for 0.8 s, a pedestal with a
button rises out of the floor; pressing **E** opens the exit door.

**Feedback:** the HUD status reads *too short — lower the lamp*, *runs past — raise the lamp*,
*misses the mark — move sideways*, *light the mark*, or *on the mark — hold it*.

**Example solution:** place the lamp ~4 m behind the pillar on the line from the mark
through the pillar, aim at the mark (T), height ≈ 3.8–4.0 m (the automated test found the
button at 3.90 m and verified that 5.2 m and 1.4 m do *not* trigger it).

**Why a carried lamp can't cheat it:** at hand height (~1.2 m, below the pillar top) the
shadow is infinitely long, so the "beyond" probe is shadowed too → *too long*.

---

## Room 2 — The Rotating Ring (medium)

**Environment:** a brass ring (r = 1 m) hung from the ceiling, rotating about the vertical
axis (16 s per turn), a pale projection screen on the far wall, a lever console, a locked
door, a battery cell, a red rule glyph and a cyan floor mark.

**Concept:** the ring's shadow is the perspective projection of a circle. Its aspect ratio
is `|n · v|`, where *n* is the ring-plane normal and *v* the unit vector from lamp to ring.
As the ring turns, the shadow breathes from a line to a full circle twice per revolution.

**Solve condition** (`Room2.pullLever`, evaluated at the instant **E** is pressed):

1. a lamp is on and the ring centre is inside its beam;
2. all 16 rim points, projected from the lamp onto the screen plane, fall on the screen;
3. circularity `|n · v| ≥ 0.966` on Normal (≈ ±15° of rotation, ~1.3 s window);
   Easy 0.94, Hard 0.982.

If the lamp is not at the ring's height, *v* has a vertical component and the maximum
circularity drops — so the player must position the lamp correctly **and** time the pull.
A failed pull plays an error, explains why (not lit / off-screen / wrong moment) and costs
250 points. Success stops the ring, gilds it, and opens the door.

---

## Room 3 — The Pendulum Crossing (hard)

**Environment:** entry ledge → chasm A (6 m) → island → chasm B (6 m) → exit ledge with a
sealed door. Four pendulums hang from the 9 m ceiling with heavy horizontal plates:

| Pendulum | Chasm | Pattern | Length | Speed | Bob |
|---|---|---|---|---|---|
| P1 | A | planar, sideways (X) swing | 5.7 m | 0.8 | disc r 0.62 |
| P2 | A | planar, along the path (Z) | 5.6 m | 0.9 | plate 0.72 m |
| P3 | B | **conical** (circular) | 5.7 m | 0.7 | disc r 0.76 |
| P4 | B | planar, **diagonal** swing | 5.5 m | 0.85 | plate 0.85 m |

Angular frequency ω = √(g/L)·speed (real pendulum physics), different phases.

**Rule:** the chasm floor ("phantom floor") is solid **only inside a real cast shadow**:
`isShadowPlatform(P)` is true when at least one lamp's beam covers P **and** every lamp
whose beam covers P is blocked by a pendulum. Lit void and unlit darkness are both
bottomless. The player can **jump** (Space, ≈1 m high, ≈0.75 s airborne, ≈2.5 m walking /
≈4 m sprinting): in the air nothing needs to support you, so a jump bridges a gap between two
shadows — but the landing spot must be shadow, and no jump clears a 6 m chasm on its own.
Standing on void for more than the coyote time (0.3 s Normal) → fall,
respawn at the last ledge, −10 s and −300 points.

**Rendering the rule:** the phantom floor is a `MeshPhongMaterial` patched with
`onBeforeCompile`. After the lighting loop (shadow maps applied), the shader compares the
real direct light with the *expected unshadowed* light from the same lamps; covered pixels
receiving < 25–55 % of the expected light are drawn as obsidian tiles with cyan seams —
exactly the walkable area. The automated test compared an overhead render against the
CPU platform map and they match.

**Two lamps:** Lamp 1 (yours) must be placed on the entry ledge, raised high and aimed into
chasm A. Lamp 2 is bolted to the island: select it with **Tab**, switch it on (**L**), click
the island floor / right-drag to move it, raise it (**R**) and aim it (**T**/arrows) into
chasm B — all remotely from the entry ledge or the island.

**Interference (the two-lamp twist):** Lamp 1, aimed into chasm A from the entry ledge,
throws its beam ~14 m forward — far enough to flood chasm B. A point lit by *any* lamp is
void, so B's pendulum shadows are washed out until the player selects Lamp 1 from the
island (**Tab**) and switches it off (**L**). The HUD status warns about this, and the plaque
says *"Where two lights meet, shadows die."*

**Fairness check:** `tests/solver.js` brute-forces reachability over time (0.4 m grid,
0.12 s steps, 3.6 m/s walking speed, and the game's 0.3 s coyote rule) using the game's
own platform test. Measured over 11 start times each:

| Set-up | Chasm A | Chasm B (Lamp 1 off) |
|---|---|---|
| lamp carried at hand height | **no path** | — |
| lamp 0.7 m from the edge, 5.5 m high | crossable, avg 3.5 s incl. waiting (1.9–6.1 s) | crossable, avg 2.3 s |
| 0.7 m from the edge, 4.0 m high | avg 2.7 s | avg 3.1 s |
| 1.5 m from the edge, 4.5 m high | **no path** | avg 3.0 s |
| 1.5 m from the edge, 6.0 m high | avg 2.4 s | avg 2.4 s |
| 2.5 m from the edge, 5.5 m high | **no path** | avg 3.9 s (up to 6.5 s) |
| Chasm B with Lamp 1 still on | — | **no path** |

So the chasms are only crossable with a deliberate lamp set-up, the player must usually
wait for the right swing (timing), and several reasonable set-ups work (fair). The
automated test then makes the player follow solver paths under the real game physics.

**Final exit:** the door carries a sigil that glows only under **red** light. Switch a lamp
to red (**C**), aim it at the door (**T**) and press **E** to break the seal, then walk into
the moonlit vestibule → victory.

---

## Coloured light (bonus)

| Colour | Reveals |
|---|---|
| Red | Room 1 battery stash (glyph + the cell itself), Room 2 rule text, Room 3 exit seal |
| Cyan | Room 1 "the tip falls here", Room 2 lamp spot "2.6 m", Room 3 "light from high above" |

Glyphs use a `ShaderMaterial` that computes, per pixel, whether a lamp of the matching
colour illuminates it (same cone formula), so they appear exactly where the beam sweeps.
