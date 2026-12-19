# Putting Shadow Walker on GitHub (with commits from every member)

The brief requires a GitHub repository with **commits by all team members**. Each member
should commit the modules they own (see `CONTRIBUTION_SHEET.md`) from their own GitHub
account, so the history honestly shows who did what.

## 1. Create the repository (one member)
1. On github.com: **New repository** → name `shadow-walker` → Public → *no* README (we have one).
2. Settings → Collaborators → invite the other two members.

## 2. First push (the same member)
```bash
cd shadow-walker
git init
git config user.name  "Your Name"
git config user.email "you@example.com"
git add index.html style.css server.js package.json README.md .gitignore vendor src/main.js src/Game.js src/utils/helpers.js
git commit -m "Project skeleton: page, server, Three.js, game loop"
git branch -M main
git remote add origin https://github.com/<account>/shadow-walker.git
git push -u origin main
```

## 3. Each member adds their own part
Every member clones the repo, copies in **their** files from the project, and commits with
their own name/account. Suggested split:

| Member | `git add …` |
|---|---|
| Ahmed | `src/CameraController.js src/Player.js src/InputController.js src/CollisionSystem.js src/LampController.js` |
| Fares | `src/LightingSystem.js src/ShadowSystem.js src/MaterialLibrary.js src/utils/textures.js src/objects/Lamp.js src/objects/HiddenSymbol.js` |
| Islam | `src/rooms src/objects/RotatingRing.js src/objects/Pendulum.js src/objects/Door.js src/objects/Switch.js src/objects/Pillar.js src/objects/BatteryCell.js src/Timer.js src/BatterySystem.js src/ScoreSystem.js src/GameUI.js src/AudioSystem.js` |
| Anyone | `docs tests assets tools start-windows.bat start-windows.ps1` |

```bash
git clone https://github.com/<account>/shadow-walker.git
cd shadow-walker
# copy your files in, then:
git add <your files>
git commit -m "Add lighting & shadow system"      # describe your part
git pull --rebase
git push
```
Further improvements (tuning, fixes, docs) should keep going through each member's own commits.

## 4. Playable demo on GitHub Pages
Repository → **Settings → Pages** → Source: *Deploy from a branch* → `main` / root → Save.
After a minute the game is live at `https://<account>.github.io/shadow-walker/` — put this
link in the README and the report. No build step is needed.
