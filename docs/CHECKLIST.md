# Requirements checklist — course brief

✅ = implemented and verified by the automated playthrough (`tests/run-tests.py`, 53/53) · ☑ = implemented, checked visually · ✍ = the team must do this

## 3. Functional requirements
| Requirement | Status | How Shadow Walker meets it |
|---|---|---|
| A. 3D environment + geometric objects | ✅ | Three-room museum built from primitives: walls, floors, pillar, ring, pendulums, doors, busts, display cases |
| B. Dynamic camera moved by user input | ✅ | First-person camera, WASD + Pointer Lock mouse look |
| C. ≥1 light; diffuse / specular / Phong | ✅ | Spot + point light per lamp, Phong materials with per-surface specular, real-time shadow maps |
| D. ≥2 textured objects or different materials | ☑ | 6 procedural textures + bump maps; 14 materials with different shininess/specular |
| E. ≥3 types of input | ✅ | Keyboard movement, mouse look, mouse clicks, right-drag, E to activate/collect/open |
| F. ≥1 animated element | ✅ | Rotating ring, 4 swinging pendulums, doors, rising pedestal, lever, smooth lamp motion, falling |
| G. Simple objective | ✅ | Solve 3 rooms and reach the exit before timer/battery run out; score |

## 4. Technical requirements
| Requirement | Status | Where |
|---|---|---|
| Model / view / projection | ✅ ☑ | Report §4.2; live overlay (I key) |
| Translate, scale, rotate | ✅ | Lamp T·S·R hierarchy, ring/pendulum rotation, scaled unit primitives |
| Camera controls | ✅ | `CameraController.js` |
| Real-time rendering at ~30–60 FPS | ☑ ✍ | Quality presets + room culling; **check with Settings → Show FPS on the presentation laptop** (headless tests use software rendering, so they can't measure real FPS) |
| Working render pipeline | ✅ | Three.js WebGL renderer, shadow passes + main pass |
| Organised structure, named classes, comments | ☑ | `src/` modules per team member, JSDoc headers on every file |
| Git commits by all members | ✍ | Follow `GITHUB.md` — each member commits their own modules |

## 5. Deliverables
| Deliverable | Status | File |
|---|---|---|
| Report PDF 8–10 pages with the 7 required sections | ☑ | `REPORT.pdf` (sections 1–7 in the brief's order + 2 short appendices) |
| Demo video 2–5 min (gameplay, interaction, camera, animation, goal) | ✍ | Shot list in `DEMO_VIDEO.md` |
| GitHub repo: source, assets, README | ✍ | Everything is ready; push per `GITHUB.md` |
| Team contribution sheet | ✍ | `CONTRIBUTION_SHEET.md` — fill in % and sign |
| Final presentation 5–7 min + live demo | ☑ | `PRESENTATION.md` |

## 7. Evaluation criteria
| Category (marks) | Evidence |
|---|---|
| Game graphics & mechanics (10) | Real-time shadow puzzles, Phong + PBR, PCF, custom shaders, timer/battery/score |
| Code quality & clarity (10) | Modular `src/`, commented, automated tests |
| Report quality (10) | `REPORT.pdf` follows the brief's structure with 10 screenshots |
| Presentation & teamwork (10) | `PRESENTATION.md` (speaker split), contribution sheet, per-member commits |
| Creativity / extra (10 + 5 bonus) | Soft shadows, draining battery, coloured-light symbols, synthesised sound & music, score, two interfering lamps, matrix overlay & light depth view, difficulty levels |
