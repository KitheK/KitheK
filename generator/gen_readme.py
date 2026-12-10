"""Write README.md (main layout) and README-alt.md (gallery layout)."""
import json, os
R = '/workspace/github-profile-v2/'
U = 'KitheK'
PAGES = f'https://kithek.github.io/{U}/site'      # GitHub Pages for the profile repo (enable Pages: main / root)
RAW = f'https://raw.githubusercontent.com/{U}/{U}/output'
ROUTES = json.load(open('/workspace/gh-readme-work/sierra/app/src/main/res/raw/curated_routes.json'))
ROUTES = ROUTES if isinstance(ROUTES, list) else ROUTES['routes']
CH = json.load(open('/workspace/gh-v2-work/head/chapters.json'))
from headings import SHOTS

def img(src, alt, w='100%', href=None):
    t = f'<img src="{src}" width="{w}" alt="{alt}">'
    return f'<a href="{href}">{t}</a>' if href else t

def pic(name, alt='', w='100%', href=None):
    """a card-convention plate (one light variant, like the project cards, on GitHub light and dark)"""
    t = f'<img src="assets/{name}.svg" width="{w}" alt="{alt}">'
    return f'<a href="{href}">{t}</a>' if href else t
FRAME_TOP = f'<p align="center">{pic("frame-top")}</p>'
FRAME_BOTTOM = f'<p align="center">{pic("frame-bottom")}</p>'
DIVIDER = f'<p align="center">{pic("divider")}</p>'

def car():
    views = ''.join(img(f'assets/car/view-{v}.png', f'{v} view of the EV1 car', '24%', f'{PAGES}/car/#{v}') for v in ('front', 'side', 'top', 'iso'))
    return f'''<p align="center">{img('assets/card-car.svg', 'Vehicle Model: UBCO Motorsports EV1', href='https://github.com/KitheK/Vehicle-Model-V2')}</p>

<p align="center">{img('assets/car/ev1-turntable.gif', 'The real EV1 car.glb turning on a plate-12 ring, rendered with three.js', href=f'{PAGES}/car/#iso')}</p>
<p align="center">{img('assets/car/ev1-drive.gif', 'The EV1 car driving across the page, wheels turning')}</p>
<p align="center">{views}</p>
<p align="center"><sub><kbd>⟳ drag to orbit</kbd> click a view to open the 3D model · <kbd>↗ open live</kbd> <a href="https://vehicle-model-v2.kithekisia.workers.dev/hud.html">live HUD</a> · <kbd>↗ open live</kbd> <a href="https://kithek.github.io/fsae-ev-endurance-map/">FSAE endurance map</a></sub></p>

<details>
<summary><b>The model</b>: what is being rendered</summary>

- `public/car.glb` from [Vehicle-Model-V2](https://github.com/KitheK/Vehicle-Model-V2): Blender-exported glTF 2.0 (from the Assetto Corsa kn5), 145 meshes, 29 PBR materials (clearcoat + specular).
- Normalised the same way the HUD does it: nose on +X, wheelbase scaled to 1.62 m, wheels pivoted on their hubs so they turn.
- The GIFs are headless three.js r160 renders; the [3D page]({PAGES}/car/) loads a meshopt + WebP copy (5.6 MB instead of 20.7 MB).
- Colours: EV1 body `#1a1a1a`, cyan `#00aeef`, lime `#d4ff00`, white `#f4f4f4` (from the project's `qss_viz.py`).
</details>

<p align="center">{img('assets/car/vm-pipeline.svg', 'How a lap is made: the OpenVEHICLE workbook goes to XML and the C++ fsae6dof model, the OpenTRACK map is meshed, a quasi-steady-state lap is solved in Python, and the HUD shows it with the Blender-exported car', href='https://github.com/KitheK/Vehicle-Model-V2/tree/main/src/core/vehicles')}</p>

<p align="center">{img('assets/car/vm-track.svg', 'The real QSS lap of the FSAE Electric Endurance 2026 map, coloured by speed, with a car marker driven by the lap time channel and synced speed, throttle and brake traces', href='https://vehicle-model-v2.kithekisia.workers.dev/hud.html')}</p>

<p align="center">{img('assets/car/vm-numbers.svg', 'Key numbers from ubco-2026-ev.xml and the C++ model')}</p>

<details>
<summary><b>The C++</b>: what the FSAE model adds to fastest-lap</summary>

- **`src/core/vehicles/fsae6dof.h`** (267 lines): `fsae6dof<Timeseries_t>` assembles four `Tire_pacejka_std` tyres, a steering front axle (`STEERING_WITH_KAPPA`), a powered rear axle with a viscous limited-slip differential (`POWERED_WITH_DIFFERENTIAL`) and `Chassis_car_6dof_fsae`. It is built for `double` and for `CppAD::AD<double>`, on Cartesian and curvilinear roads. Steady state has 10 unknowns and 14 equations; it refuses tracks with elevation.
- **`src/core/chassis/chassis_car_6dof_fsae.{{h,hpp}}`** (170 + 177): kart-style heave, roll and pitch, plus throttle and brake-bias controls, an aero pressure centre with heave- and pitch-dependent CL/CD maps, and four tyre-temperature states. Grip scales as `1 − sensitivity·((T − T_opt)/T_opt)²`, clamped to 0.5–1.1; each tyre heats from its own dissipation and cools towards ambient.
- **`src/core/chassis/axle_car_6dof_fsae.{{h,hpp}}`** (277 + 255): a wheel rate in series with tyre radial stiffness plus a damper and anti-roll per axle, linear camber and toe against roll, per-wheel slip and a regen coefficient.
- **`src/core/actuators/engine.hpp`**: an EV envelope when the car XML has `peak-torque`: motor torque = throttle × min(peak torque, P<sub>max</sub> / ω), so 240 N·m low down and 80 kW above.
- **`src/test/vehicles/fsae6dof_test.cpp`** (415 lines, 18 GTest cases): straight running stays finite, the motor is torque-limited at low speed and power-capped above, battery energy integrates motor power, CL rises as ride height drops, tyres heat when sliding, grip peaks near the optimum temperature, load moves to the outside tyres, regen power is negative, the zero-g steady state solves, and a G-G diagram runs.
- **`src/main/c/fastestlapc.cpp`**: registers the `fsae-6dof` type so Python reaches it through `ctypes` (`create_vehicle_from_xml`, `gg_diagram`, `optimal_laptime`). Engine: [fastest-lap](https://github.com/juanmanzanero/fastest-lap) by Juan Manzanero (MIT), with Ipopt, CppAD and TinyXML-2.
- **Honest scope.** The published lap uses a Python G-G built from car fields; the C++ `gg_diagram()` path runs when the car XML is present. The transient `optimal_laptime()` is registered but not yet a green FSAE run. Not modelled: unsprung masses, 3D wishbone kinematics, battery state of charge as a state, banking or elevation.
</details>

<details>
<summary><b>The mapping</b>: from the official FSAE map to a lap on satellite imagery</summary>

- **Source.** The official FSAE Electric 2026 Endurance map, traced to `official_line.geojson`: a 165-point WGS84 line, about 1,218 m, at Michigan International Speedway (origin 42.0679 N, 84.2371 W).
- **Workbook.** `fsae_ev_2026_endurance.xlsx` follows OpenTRACK: a `Shape` sheet of 449 straight / left / right segments totalling 1,224.9 m (lengths in whole feet × 0.3048, radii scaled to keep each turn angle), plus `OfficialLine`, `MapCorners` and `Locations` (MIS, UBCO Lot H, UBC Main Mall).
- **Meshing.** `opentrack_xlsx.py` turns the Shape rows into a 1 m mesh and fastest-lap circuit XML with a constant half-width; `xlsx_to_track.py` is the CLI.
- **Georeferencing.** `hud_georef.py` projects WGS84 to local metres and fits the mesh to the official line with a rigid Kabsch transform (rotation and translation), so Esri tiles and GeoJSON circuits sit under the simulated car. The HUD can also place the same track at UBCO or UBC.
- **Also on the HUD map:** seven other racing lines (FSAE IC 2026, Spa, Monaco, Silverstone, Monza, Catalunya, Suzuka) from `famous_maps.py`, and an [interactive overlay of the official line](https://kithek.github.io/fsae-ev-endurance-map/).
</details>

<details>
<summary><b>The modelling</b>: the car you see, and the car the maths sees</summary>

- **The 3D car.** `public/car.glb` is an Assetto Corsa `.kn5` car brought through Blender (glTF 2.0 exporter v5.3.43): 145 meshes, 315 nodes, 29 materials. The node names suggest a third-party AC mod, so its licence is unverified. The HUD and this page normalise it the same way (nose on +X, wheelbase scaled to 1.62 m, wheels pivoted on `WHEEL_*` nodes).
- **The physics car.** `ubco-2026-ev.xlsx` (OpenVEHICLE layout) is converted by `xlsx_to_xml.py` into `ubco-2026-ev.xml`: 277.2 kg, axles at +0.789 m and −0.831 m (1.620 m wheelbase), tracks 1.225 / 1.220 m, CL 3.77 and CD 1.40 on 1.14 m², 53 % front brake bias, 80 kW at 4.8 : 1, Pacejka tyres of 0.203 m radius.
- **The lap.** `qss_lap.py` is the OpenLAP-style three-pass solve: the corner-limited speed from `|ay| = v²|κ|`, a forward pass limited by the G-G acceleration, a backward pass limited by braking. `qss_channels.py` then rebuilds throttle, brake, steer and per-tyre loads for the HUD. Result on this map: **102.16 s** over 1,224.9 m, top speed 98 km/h.
- **Where it runs.** `qss_hud.html` / `hud.html` on a Cloudflare Worker; a Durable Object (`QssStore`) keeps the last payload, and Studio runs the same Python in the browser through Pyodide.
</details>
'''

def sierra():
    tiles = lambda rs: '\n'.join(img(f'assets/sierra/route-{r["id"]}.svg', f'{r["name"]}: {r["distanceMeters"]/1000:.1f} km, {r["difficulty"]}', '49%', f'{PAGES}/sierra/#{r["id"]}') for r in rs)
    return f'''<p align="center">{img('assets/card-sierra.svg', 'Sierra: Android route discovery', href='https://github.com/KitheK/Sierra')}</p>

<p align="center"><a href="{PAGES}/sierra/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sierra/sierra-map-dark.svg">
  <img src="assets/sierra/sierra-map-light.svg" width="100%" alt="Sierra's curated Vancouver routes on a map; each featured route draws itself and a tracking dot runs it">
</picture></a></p>

<p align="center"><sub><kbd>▸ click a route</kbd> to open it on the live map · <kbd>↗ open live</kbd> <a href="{PAGES}/sierra/">all ten routes</a></sub></p>

<p align="center">
{tiles(ROUTES[:4])}
</p>

<details>
<summary><b>All ten curated routes</b></summary>
<p align="center">
{tiles(ROUTES[4:])}
</p>
</details>

<details>
<summary><b>How Sierra draws a map</b></summary>

- Mapbox `STANDARD` in light mode, `DARK` in dark mode; route line `#2C5926` at 8 px, start pins `#E65100`, the selected curated route `#FF9800` at 6 px. This README follows your GitHub theme the same way.
- Routes and their stats come straight from `res/raw/curated_routes.json`. The basemap here is OpenStreetMap (no token), toned to the app's `colors.xml`.
- Also in the app: GPS recording, a community feed, achievements. [Demo video](https://drive.google.com/file/d/1FHsYZOYHw-GWAAX2CFp5hWni6GBf1viO/view).
</details>
'''

def capstone():
    fig = (f'<p align="center">{img("assets/capstone/fig-a-desk.svg", "Frontend :5173", href="https://499team1.com/chapters/02-desk")}<br>'
           f'{img("assets/capstone/fig-b-door.svg", "Kong :8000", href="https://499team1.com/chapters/03-door")}<br>'
           + ''.join(img(f'assets/capstone/fig-c-{k}.svg', n, '20%', f'https://499team1.com/chapters/{s}') for k, n, s in
                     [('auth', 'Auth :8002', '04-asking'), ('agent', 'Agentic :8003', '05-loop'), ('mcp', 'mcp-canvas', '06-canvas'), ('conn', 'Connector', '06-canvas'), ('notify', 'Notify :8004', '07-wire')])
           + f'<br>{img("assets/capstone/fig-d-memory.svg", "Redis, Postgres, ClickHouse, documents", href="https://499team1.com/chapters/08-kept")}<br>'
           f'{img("assets/capstone/fig-e-outside.svg", "Canvas, LiteLLM, Resend", href="https://499team1.com/chapters/01-shape")}</p>')
    chap = '\n'.join(img(f'assets/capstone/chapter-{s}.svg', f'Chapter {n}: {t}', '32%', f'https://499team1.com/chapters/{s}') for n, s, t in CH)
    shots = '\n'.join(img(f'assets/capstone/shot-{f}.jpg', t, '49%', 'https://499team1.com/chapters/02-desk') for f, t, c in SHOTS)
    return f'''<p align="center">{img('assets/card-capstone.svg', 'Conductor: COSC 499 capstone', href='https://499team1.com')}</p>

<p align="center">{img('assets/capstone/conductor-chat.svg', 'Conductor moving a midterm: tools proposed, the write pauses, the instructor approves, Canvas is updated', href='https://499team1.com/chapters/05-loop')}</p>

{fig}
<p align="center"><sub><kbd>▸ click a room</kbd> of FIG. 001 to read its chapter · <kbd>↗ open live</kbd> <a href="{PAGES}/capstone/">interactive version</a></sub></p>

<p align="center">{img('assets/capstone/libretto-title.svg', 'Libretto: the nine-chapter manual for Conductor', href='https://499team1.com')}</p>
<p align="center">
{chap}
</p>
<p align="center"><sub><kbd>▸ click a chapter</kbd> to read it at <a href="https://499team1.com">499team1.com</a></sub></p>

<details>
<summary><b>Walk through Conductor</b>: the real screens</summary>
<p align="center">
{shots}
</p>
</details>
'''

def codesweep():
    clips = [('sim', 'Simulator'), ('stage', 'Live Roomba on stage'), ('teach', 'Teach it to see'), ('prize', '1st Place, BCHacks 2026')]
    tiles = '\n'.join(img(f'assets/codesweep/tile-{k}.jpg', t, '49%', f'assets/codesweep/clip-{k}.gif') for k, t in clips)
    return f'''<p align="center">{img('assets/card-codesweep.svg', 'CodeSweep: 1st Place Overall, BCHacks 2026', href='https://github.com/KitheK/Code-Sweep')}</p>

<p align="center">{img('assets/codesweep/codesweep-blocks.svg', 'Blockly blocks snap into a program and the Roomba drives a square in the simulator', href='https://devpost.com/software/code-sweep')}</p>
<p align="center">{img('assets/codesweep/codesweep-see.gif', 'Real footage: MediaPipe hand landmarks and an object box while teaching the robot what ketchup is', href='https://github.com/KitheK/Code-Sweep')}</p>

<p align="center">
{tiles}
</p>
<p align="center"><sub><kbd>▶ click a still to play the clip</kbd> · <kbd>↗ open</kbd> <a href="https://devpost.com/software/code-sweep">Devpost</a></sub></p>

<details>
<summary><b>How it works</b></summary>

- Students snap Blockly blocks (or write Python) in the browser; the same program runs in the simulator and on a retired Roomba 650 driven by an ESP32-S3.
- **Teach**: hold an object to the camera and name it. MediaPipe finds the hand and the object; the name becomes a variable (`when I see ketchup`).
- **Run**: the robot's own camera looks for what it was taught and fires the matching blocks.
- Block colours are the app's own (`blocks.ts`): Start `#FFBF00`, Move `#4C97FF`, Sound `#CF63CF`, Control `#FFAB19`, See `#0FBD8C`.
</details>
'''

def dyno():
    return f'''<p align="center">{img('assets/card-dyno.svg', 'Dyno Project: UBCO Motorsports water-brake dynamometer software', href='https://github.com/UBCO-Motorsports/Dyno-Project')}</p>

<p align="center">{img('assets/dyno/dyno-rig.svg', 'The rig split into mechanical, sensing, real-time controller and laptop blocks with what exists; the run state machine with its safe command; a simulated run; and the timeline to 11 January 2027', href='https://github.com/UBCO-Motorsports/Dyno-Project')}</p>

<p align="center"><sub><kbd>▸ click the rig</kbd> to open the repo, its issues and docs</sub></p>

<details>
<summary><b>The Dyno Project</b>: what is built, and what is not yet</summary>

The team has a Land and Sea water-brake dynamometer whose maker and software are gone. The machine under test is the EV2 motor and its controller; load is set by how much water a valve lets into the brake. I lead the project and wrote 35 of the 45 commits on `main`. The project ends on 11 January 2027.

| Built (on `main`, tested against a simulator) | Not built yet |
|---|---|
| `power.py`, `torque.py`, `limits.py` (150 N·m, 7,000 rpm, power cap below 80 kW) | controller board choice (#37) and firmware (#42) |
| `calibration.py`: least-squares fit, residual error, printable sign-off record | bench calibration with dead weights (#30) |
| `run_state.py` + `watchdog.py`: every stop, fault or lost heartbeat forces a safe command | laptop-to-controller link: PR #90 is open, not merged |
| `log_csv.py`, `log_schema.py`, `summary.py`, `plot.py`: one CSV per run, read back and checked | answers to the 18 open questions for the sub-teams (none recorded in the repo yet) |
| `pedal.py`, `can_decode.py`, `ports.py`, `simulator.py`, `readout.py`, `operator_app.py` (tkinter) | first spin (#31) and validation report (#47), both gated on safety sign-off |

- **134 tests** pass across 21 files (run again today); CI runs Python 3.11 and 3.14 plus a guardrail script that stops the laptop code from opening serial or CAN ports.
- Every hardware number in the code is still an unapproved example. Nothing has run on the real rig, and the MVP and validation dates (26 Nov, 3 Dec) passed without a spin.
- The repo is run as a queue of one-hour issues with a coding agent and a review agent in GitHub Actions, so newer members can pick up work.
</details>
'''

def activity():
    return f'''<p align="center">{pic('ascii-snake', 'An ASCII snake eating ASCII drawings of the car, the map pin, the robot, the chat window and the dyno gauge, with a score counter')}</p>

<a href="https://github.com/KitheK"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="{RAW}/hud-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="{RAW}/hud-light.svg">
  <img alt="ASCII telemetry HUD: contributions, active days, a 52-week sparkline, languages as block bars, a streak monitor and a terminal readout of recent repos" src="{RAW}/hud-light.svg" width="100%">
</picture></a>

<p align="center"><sub><kbd>↗ open profile</kbd> click the telemetry to open github.com/KitheK</sub></p>

<details open>
<summary><b>Activity graph</b></summary>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="{RAW}/snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="{RAW}/snake-light.svg">
  <img alt="Activity graph: a snake crossing the contribution calendar; the days with contributions are filled in cyan, darker for busier days" src="{RAW}/snake-light.svg" width="100%">
</picture>
</details>
'''

ALSO = '''<p align="center"><sub>
<b>Also</b> · <a href="https://github.com/KitheK/Alfred-Financial-Intelligence">Alfred</a>, a finance agent that spots duplicate SaaS charges and negotiates the renewal ·
<a href="https://kithek.github.io/fsae-ev-endurance-map/">FSAE endurance map</a> ·
<a href="https://github.com/UBCO-Motorsports/Dyno-Project">UBCO Motorsports Dyno</a><br>
Now: COSC 407 · GISC 380 · MATH 220 · MATH 319, UBC Okanagan
</sub></p>'''

CREDITS = '''<p align="center"><sub>
Ornament after three plates only, drawn in the project-card style: E. Mulier, <i>Lettres et Enseignes</i> p.01 (the title page and its illuminated L);
A. Mucha, <i>Documents décoratifs</i> pl.12 (the ringed, arched panel) and pl.30 (pods, whiplash stems, blossoms).
Headings set in Libretto Paléologue, drawn as outlines. Maps © OpenStreetMap contributors.
</sub></p>'''

import re
def expand_cue(t):
    """every folded <details> says so: a small '▸ expand' key cap on its summary"""
    return re.sub(r'(<details>\s*<summary>)(.*?)(</summary>)', lambda m: m.group(1) + m.group(2) + ' <kbd>▸ expand</kbd>' + m.group(3), t, flags=re.S)

def main():
    intro = f'<p align="center">{pic("ascii-hero", "Kithe Kisia, Software Engineer, UBC: the GitHub avatar as an ASCII portrait in a Mucha-style ring with blossoms, the name set as an ASCII poster with an illuminated K, and the recent projects: Vehicle Model, Dyno, Sierra, Conductor, CodeSweep")}</p>'
    links = ('<p align="center"><sub><kbd>↗ open live</kbd> <a href="https://499team1.com">499team1.com</a> · <kbd>↗ open</kbd> <a href="https://devpost.com/software/code-sweep">Devpost</a> · '
             f'<kbd>↗ open live</kbd> <a href="{PAGES}/">live pages</a> · <kbd>▸ every card, figure and still below is a link</kbd></sub></p>')
    skills = f'<p align="center">{pic("skills", "Tech stack and skills: languages, frameworks and libraries, infrastructure and tools, hardware and embedded, and the coding concepts used across the projects")}</p>'
    md = '\n\n'.join([intro, links, skills, DIVIDER, car(), DIVIDER, dyno(), DIVIDER, sierra(), DIVIDER, capstone(), DIVIDER, codesweep(), DIVIDER, ALSO, FRAME_TOP, activity(), CREDITS, FRAME_BOTTOM]) + '\n'
    md = expand_cue(md)
    open(R + 'README.md', 'w').write(md)
    # alternative: one gallery table, heroes only, everything else folded away
    alt = '\n\n'.join([intro, links, skills, DIVIDER,
        f'''<table>
<tr><td width="50%">{img('assets/card-car.svg', 'Vehicle Model', href='https://github.com/KitheK/Vehicle-Model-V2')}{img('assets/car/ev1-turntable.gif', 'EV1 turntable', href=f'{PAGES}/car/')}</td>
<td width="50%">{img('assets/card-sierra.svg', 'Sierra', href='https://github.com/KitheK/Sierra')}<a href="{PAGES}/sierra/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/sierra/sierra-map-dark.svg"><img src="assets/sierra/sierra-map-light.svg" width="100%" alt="Sierra routes"></picture></a></td></tr>
<tr><td>{img('assets/card-capstone.svg', 'Conductor', href='https://499team1.com')}{img('assets/capstone/conductor-chat.svg', 'Conductor chat', href='https://499team1.com/chapters/05-loop')}</td>
<td>{img('assets/card-codesweep.svg', 'CodeSweep', href='https://github.com/KitheK/Code-Sweep')}{img('assets/codesweep/codesweep-blocks.svg', 'CodeSweep blocks', href='https://devpost.com/software/code-sweep')}</td></tr>
</table>''',
        f'<details><summary><b>Vehicle Model: the pipeline, the lap and the numbers</b></summary><p align="center">{img("assets/car/vm-pipeline.svg", "pipeline")}{img("assets/car/vm-track.svg", "QSS lap")}{img("assets/car/vm-numbers.svg", "numbers")}</p></details>',
        f'<details><summary><b>Dyno Project: UBCO Motorsports</b></summary><p align="center">{img("assets/card-dyno.svg", "Dyno Project", href="https://github.com/UBCO-Motorsports/Dyno-Project")}{img("assets/dyno/dyno-rig.svg", "Dyno rig status")}</p></details>',
        f'<details><summary><b>EV1: four views</b></summary><p align="center">' + ''.join(img(f'assets/car/view-{v}.png', v, '24%', f'{PAGES}/car/#{v}') for v in ('front', 'side', 'top', 'iso')) + '</p></details>',
        f'<details><summary><b>Sierra: ten curated routes</b></summary><p align="center">' + '\n'.join(img(f'assets/sierra/route-{r["id"]}.svg', r['name'], '49%', f'{PAGES}/sierra/#{r["id"]}') for r in ROUTES) + '</p></details>',
        '<details><summary><b>Conductor: FIG. 001 and the Libretto chapters</b></summary>\n\n' + capstone().split('</p>\n\n', 2)[2] + '\n</details>',
        f'<details><summary><b>CodeSweep: real footage</b></summary><p align="center">{img("assets/codesweep/codesweep-see.gif", "teach it to see")}</p><p align="center">' + '\n'.join(img(f'assets/codesweep/tile-{k}.jpg', k, '49%', f'assets/codesweep/clip-{k}.gif') for k in ('sim', 'stage', 'teach', 'prize')) + '</p></details>',
        ALSO, activity(), CREDITS, FRAME_BOTTOM]) + '\n'
    alt = expand_cue(alt)
    open(R + 'README-alt.md', 'w').write(alt)
    print('README.md', len(md), 'README-alt.md', len(alt))

if __name__ == '__main__':
    main()
