<p align="center"><img src="assets/ascii-hero.svg" width="100%" alt="Kithe Kisia, Software Engineer, UBC: the GitHub avatar as an ASCII portrait in a Mucha-style ring with blossoms, the name Kithe drawn in ASCII as an Italianno script with a light-blue shadow, and the recent projects: Vehicle Model, Dyno, Sierra, Conductor, CodeSweep"></p>

<p align="center"><sub><kbd>↗ open live</kbd> <a href="https://499team1.com">499team1.com</a> · <kbd>↗ open</kbd> <a href="https://devpost.com/software/code-sweep">Devpost</a> · <kbd>↗ open live</kbd> <a href="https://kithek.github.io/KitheK/site/">live pages</a> · <kbd>▸ every card, figure and still below is a link</kbd></sub></p>

<p align="center"><img src="assets/skills.svg" width="100%" alt="Tech stack and skills: languages, frameworks and libraries, infrastructure and tools, hardware and embedded, and the coding concepts used across the projects"></p>

<p align="center"><img src="assets/divider.svg" width="100%" alt=""></p>

<table>
<tr><td width="50%"><a href="https://github.com/KitheK/Vehicle-Model-V2"><img src="assets/card-car.svg" width="100%" alt="Vehicle Model"></a><a href="https://kithek.github.io/KitheK/site/car/"><img src="assets/car/ev1-turntable.gif" width="100%" alt="EV1 turntable"></a></td>
<td width="50%"><a href="https://github.com/KitheK/Sierra"><img src="assets/card-sierra.svg" width="100%" alt="Sierra"></a><a href="https://kithek.github.io/KitheK/site/sierra/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/sierra/sierra-map-dark.svg"><img src="assets/sierra/sierra-map-light.svg" width="100%" alt="Sierra routes"></picture></a></td></tr>
<tr><td><a href="https://499team1.com"><img src="assets/card-capstone.svg" width="100%" alt="Conductor"></a><a href="https://499team1.com/chapters/05-loop"><img src="assets/capstone/conductor-chat.svg" width="100%" alt="Conductor chat"></a></td>
<td><a href="https://github.com/KitheK/Code-Sweep"><img src="assets/card-codesweep.svg" width="100%" alt="CodeSweep"></a><a href="https://devpost.com/software/code-sweep"><img src="assets/codesweep/codesweep-blocks.svg" width="100%" alt="CodeSweep blocks"></a></td></tr>
</table>

<details><summary><b>Vehicle Model: the pipeline, the lap and the numbers</b> <kbd>▸ expand</kbd></summary><p align="center"><img src="assets/car/vm-pipeline.svg" width="100%" alt="pipeline"><img src="assets/car/vm-track.svg" width="100%" alt="QSS lap"><img src="assets/car/vm-numbers.svg" width="100%" alt="numbers"></p></details>

<details>
<summary><b>What I built</b>: Vehicle Model <kbd>▸ expand</kbd></summary>

**A lap-time simulator for UBCO Motorsports' 2026 Formula SAE electric car.** Feed it a car spreadsheet and a track map; it predicts the lap and replays it on satellite imagery.

**My role:** Built and shipped end to end (36 of the repo's 38 commits), directing Cursor's AI coding agent for much of the code. A teammate added the tyre overlay.

**What I built**
- **Extended an open-source engine.** Added an `fsae-6dof` car to the C++ [fastest-lap](https://github.com/juanmanzanero/fastest-lap): EV motor, regen, aero, heating tyres, 18 unit tests.
- **Built the lap tooling.** Python turns Excel car and track workbooks into simulator input and solves the lap in three passes.
- **Built the live HUD.** Satellite map, a 3D car with turning wheels, and synced speed, throttle and brake traces.
- **Added Studio.** Upload a workbook, run the lap in the browser (Pyodide) and rank setups.
- **Deployed it** on Cloudflare Workers.

**Stack:** <img src="assets/stack-vehicle.svg" width="539" height="24" alt="Vehicle Model stack: C++, Python, three.js, Leaflet, Pyodide, Cloudflare Workers">

**Outcome:** The default lap (FSAE Endurance 2026, 1,224.9 m) simulates at **102.16 s**: model output, not a measured lap. v1.0.0 shipped Nov 2026.

<kbd>↗ open live</kbd> [Live HUD](https://vehicle-model-v2.kithekisia.workers.dev/hud.html) · <kbd>↗ open</kbd> [Repo](https://github.com/KitheK/Vehicle-Model-V2) · <kbd>⟳ orbit</kbd> [3D car](https://kithek.github.io/KitheK/site/car/)

</details>

<details>
<summary><b>Under the hood</b>: the physics, the track and the lap solver <kbd>▸ expand</kbd></summary>

- **Car physics (C++).** Six degrees of freedom, four Pacejka tyres whose grip changes as they heat, ride-height aero, and an EV motor capped at 240 N·m low down and 80 kW above. 18 GoogleTest cases cover load transfer, regen and tyre heating.
- **Track.** The official FSAE Electric 2026 Endurance map becomes a 449-segment workbook, meshed every metre, and a rigid (Kabsch) fit places it on Michigan International Speedway imagery.
- **Lap solver.** `qss_lap.py` is an OpenLAP-style quasi-steady-state solve; `qss_channels.py` rebuilds throttle, brake, steering and tyre loads for the HUD.
- **Honest scope.** The published lap uses a Python G-G table; the C++ `optimal_laptime()` is not yet a working FSAE run. Not modelled: unsprung mass, wishbone kinematics, battery state of charge, banking, elevation.
- **Credits.** Engine: fastest-lap by Juan Manzanero (MIT). The 3D car is a third-party Assetto Corsa model; its licence is unverified.
</details>

<details><summary><b>Dyno Project: UBCO Motorsports</b> <kbd>▸ expand</kbd></summary><p align="center"><a href="https://github.com/UBCO-Motorsports/Dyno-Project"><img src="assets/card-dyno.svg" width="100%" alt="Dyno Project"></a><img src="assets/dyno/dyno-rig.svg" width="100%" alt="Dyno rig status"></p></details>

<details>
<summary><b>What I built</b>: Dyno Project <kbd>▸ expand</kbd></summary>

**Software to bring a retired water-brake dynamometer back to life**, so UBCO Motorsports can test its EV motor's torque and power in the shop. The rig's maker and software are gone.

**My role:** Built most of the software and run the software side: planning, automation, and reviewing and merging pull requests (35 of 45 commits on `main`). Teammates wrote the first power, torque and limits code.

**What I built**
- **Planned it.** One-hour GitHub issues and a delivery plan to the 11 January 2027 deadline, so new members can start fast.
- **Automated it.** An AI review agent and an overnight coding agent in GitHub Actions, plus a guardrail that stops laptop code opening serial or CAN ports.
- **Defined the log format** every run is written to, locked by tests.
- **Built the core** (Python): calibration, a run state machine and watchdog that force a safe command, a rig simulator, a tkinter operator window.

**Stack:** <img src="assets/stack-dyno.svg" width="398" height="24" alt="Dyno Project stack: Python 3.11+, pytest, tkinter, GitHub Actions">

**Outcome:** **134 tests pass** (re-run 9 Dec 2026), against a simulator only. Nothing has run on the real rig yet; the first-spin and validation issues (#31, #47) are open.

<kbd>↗ open</kbd> [Repo](https://github.com/UBCO-Motorsports/Dyno-Project) · <kbd>↗ open</kbd> [Delivery plan](https://github.com/UBCO-Motorsports/Dyno-Project/blob/main/docs/delivery-plan.md)

</details>

<details><summary><b>EV1: four views</b> <kbd>▸ expand</kbd></summary><p align="center"><a href="https://kithek.github.io/KitheK/site/car/#front"><img src="assets/car/view-front.png" width="24%" alt="front"></a><a href="https://kithek.github.io/KitheK/site/car/#side"><img src="assets/car/view-side.png" width="24%" alt="side"></a><a href="https://kithek.github.io/KitheK/site/car/#top"><img src="assets/car/view-top.png" width="24%" alt="top"></a><a href="https://kithek.github.io/KitheK/site/car/#iso"><img src="assets/car/view-iso.png" width="24%" alt="iso"></a></p></details>

<details><summary><b>Sierra: ten curated routes</b> <kbd>▸ expand</kbd></summary><p align="center"><a href="https://kithek.github.io/KitheK/site/sierra/#seawall-loop"><img src="assets/sierra/route-seawall-loop.svg" width="49%" alt="Stanley Park Seawall Loop"></a>
<a href="https://kithek.github.io/KitheK/site/sierra/#kits-point-greycliff"><img src="assets/sierra/route-kits-point-greycliff.svg" width="49%" alt="Kits Beach to Point Grey Cruise"></a>
<a href="https://kithek.github.io/KitheK/site/sierra/#false-creek-walk"><img src="assets/sierra/route-false-creek-walk.svg" width="49%" alt="False Creek Promenade Walk"></a>
<a href="https://kithek.github.io/KitheK/site/sierra/#queen-elizabeth-loop"><img src="assets/sierra/route-queen-elizabeth-loop.svg" width="49%" alt="Queen Elizabeth Park Green Loop"></a>
<a href="https://kithek.github.io/KitheK/site/sierra/#pacific-spirit-south"><img src="assets/sierra/route-pacific-spirit-south.svg" width="49%" alt="Pacific Spirit Park South Loop"></a>
<a href="https://kithek.github.io/KitheK/site/sierra/#stanley-rawlings-loop"><img src="assets/sierra/route-stanley-rawlings-loop.svg" width="49%" alt="Stanley Park Rawlings Trail"></a>
<a href="https://kithek.github.io/KitheK/site/sierra/#dear-lake-loop"><img src="assets/sierra/route-dear-lake-loop.svg" width="49%" alt="Deer Lake Loop Walk"></a>
<a href="https://kithek.github.io/KitheK/site/sierra/#central-valley-greenway-bh"><img src="assets/sierra/route-central-valley-greenway-bh.svg" width="49%" alt="Central Valley Greenway (Brentwood)"></a>
<a href="https://kithek.github.io/KitheK/site/sierra/#coal-harbour-promenade"><img src="assets/sierra/route-coal-harbour-promenade.svg" width="49%" alt="Coal Harbour Waterfront Walk"></a>
<a href="https://kithek.github.io/KitheK/site/sierra/#lynn-loop-short"><img src="assets/sierra/route-lynn-loop-short.svg" width="49%" alt="Lynn Canyon Short Loop"></a></p></details>

<details>
<summary><b>What I built</b>: Sierra <kbd>▸ expand</kbd></summary>

**An Android app for hikers, runners and cyclists:** curated Vancouver routes on a live map, GPS activity recording and a community feed.

**My role:** Designed and built the whole app solo, end to end, in Java.

**What I built**
- **Redesigned the UI.** Material 3 with light and dark themes; new home, routes, recording, profile and community screens.
- **Curated ten routes** (Seawall, Pacific Spirit, Lynn Canyon and more) as JSON with distance, time and difficulty, drawn on a Mapbox map.
- **Added route discovery** from my own Mapbox tilesets via the Tilequery API, cached in a Room database.
- **Built activity tracking:** GPS recording in a foreground service, and a profile with achievements and weekly stats.
- **Structured it** as MVVM with repositories: about 10,500 lines of Java.

**Stack:** <img src="assets/stack-sierra.svg" width="476" height="24" alt="Sierra stack: Java, Android, Material 3, Mapbox, Room, Firebase">

**Outcome:** A complete app, shown in the demo video; its ten routes are on the live map page. No user numbers to report.

<kbd>▶ watch</kbd> [Demo video](https://drive.google.com/file/d/1FHsYZOYHw-GWAAX2CFp5hWni6GBf1viO/view) · <kbd>↗ open</kbd> [Repo](https://github.com/KitheK/Sierra) · <kbd>↗ open live</kbd> [All ten routes](https://kithek.github.io/KitheK/site/sierra/)

</details>

<details><summary><b>Conductor: FIG. 001 and the Libretto chapters</b> <kbd>▸ expand</kbd></summary>

<p align="center"><a href="https://499team1.com/chapters/02-desk"><img src="assets/capstone/fig-a-desk.svg" width="100%" alt="Frontend :5173"></a><br><a href="https://499team1.com/chapters/03-door"><img src="assets/capstone/fig-b-door.svg" width="100%" alt="Kong :8000"></a><br><a href="https://499team1.com/chapters/04-asking"><img src="assets/capstone/fig-c-auth.svg" width="20%" alt="Auth :8002"></a><a href="https://499team1.com/chapters/05-loop"><img src="assets/capstone/fig-c-agent.svg" width="20%" alt="Agentic :8003"></a><a href="https://499team1.com/chapters/06-canvas"><img src="assets/capstone/fig-c-mcp.svg" width="20%" alt="mcp-canvas"></a><a href="https://499team1.com/chapters/06-canvas"><img src="assets/capstone/fig-c-conn.svg" width="20%" alt="Connector"></a><a href="https://499team1.com/chapters/07-wire"><img src="assets/capstone/fig-c-notify.svg" width="20%" alt="Notify :8004"></a><br><a href="https://499team1.com/chapters/08-kept"><img src="assets/capstone/fig-d-memory.svg" width="100%" alt="Redis, Postgres, ClickHouse, documents"></a><br><a href="https://499team1.com/chapters/01-shape"><img src="assets/capstone/fig-e-outside.svg" width="100%" alt="Canvas, LiteLLM, Resend"></a></p>
<p align="center"><sub><kbd>▸ click a room</kbd> of FIG. 001 to read its chapter · <kbd>↗ open live</kbd> <a href="https://kithek.github.io/KitheK/site/capstone/">interactive version</a></sub></p>

<p align="center"><a href="https://499team1.com"><img src="assets/capstone/libretto-title.svg" width="100%" alt="Libretto: the nine-chapter manual for Conductor"></a></p>
<p align="center">
<a href="https://499team1.com/chapters/01-shape"><img src="assets/capstone/chapter-01-shape.svg" width="32%" alt="Chapter 01: The shape of it"></a>
<a href="https://499team1.com/chapters/02-desk"><img src="assets/capstone/chapter-02-desk.svg" width="32%" alt="Chapter 02: The instructor's desk"></a>
<a href="https://499team1.com/chapters/03-door"><img src="assets/capstone/chapter-03-door.svg" width="32%" alt="Chapter 03: The door"></a>
<a href="https://499team1.com/chapters/04-asking"><img src="assets/capstone/chapter-04-asking.svg" width="32%" alt="Chapter 04: Who is asking"></a>
<a href="https://499team1.com/chapters/05-loop"><img src="assets/capstone/chapter-05-loop.svg" width="32%" alt="Chapter 05: The AI harness"></a>
<a href="https://499team1.com/chapters/06-canvas"><img src="assets/capstone/chapter-06-canvas.svg" width="32%" alt="Chapter 06: The only hand on Canvas"></a>
<a href="https://499team1.com/chapters/07-wire"><img src="assets/capstone/chapter-07-wire.svg" width="32%" alt="Chapter 07: The live wire"></a>
<a href="https://499team1.com/chapters/08-kept"><img src="assets/capstone/chapter-08-kept.svg" width="32%" alt="Chapter 08: What is kept"></a>
<a href="https://499team1.com/chapters/09-road"><img src="assets/capstone/chapter-09-road.svg" width="32%" alt="Chapter 09: How it turned"></a>
</p>
<p align="center"><sub><kbd>▸ click a chapter</kbd> to read it at <a href="https://499team1.com">499team1.com</a></sub></p>

<details>
<summary><b>Walk through Conductor</b>: the real screens <kbd>▸ expand</kbd></summary>
<p align="center">
<a href="https://499team1.com/chapters/02-desk"><img src="assets/capstone/shot-00-login.jpg" width="49%" alt="Sign in"></a>
<a href="https://499team1.com/chapters/02-desk"><img src="assets/capstone/shot-01-dashboard.jpg" width="49%" alt="Read the dashboard"></a>
<a href="https://499team1.com/chapters/02-desk"><img src="assets/capstone/shot-08-canvas-token.jpg" width="49%" alt="Connect Canvas"></a>
<a href="https://499team1.com/chapters/02-desk"><img src="assets/capstone/shot-05-ai-assistant.jpg" width="49%" alt="Ask in ordinary language"></a>
<a href="https://499team1.com/chapters/02-desk"><img src="assets/capstone/shot-06-action-history.jpg" width="49%" alt="Audit what happened"></a>
<a href="https://499team1.com/chapters/02-desk"><img src="assets/capstone/shot-02-system-health.jpg" width="49%" alt="Watch health"></a>
</p>
</details>

</details>

<details>
<summary><b>What I did on Conductor</b>: COSC 499 capstone <kbd>▸ expand</kbd></summary>

**Conductor lets instructors manage Canvas courses in plain language** ("move the midterm to next week and tell the class") without student data reaching the AI model. Every change waits for the instructor's approval.

**My role:** Member of the UBC Okanagan capstone team. I wrote Libretto, the guide to how it works, and set up the team's shared Canvas test server.

**What I built**
- **Wrote Libretto:** a nine-chapter manual with twelve figures on how the services, AI loop and privacy rules fit.
- **Made Conductor tryable in the page:** the real front end plus a mock backend I wrote, so visitors use it with no server and no real data.
- **Made a typeface,** Libretto Paléologue, an open-licensed Art Nouveau display face for the headings.
- **Built and published the site** (React, TypeScript, Vite, Vitest) on Cloudflare Pages at 499team1.com.
- **Set up the Canvas test server:** DigitalOcean deploy scripts and a repeatable seed script for test users and courses.

**Stack:** <img src="assets/stack-conductor.svg" width="814" height="24" alt="Conductor stack: React, TypeScript, Vite, Cloudflare Pages, Python; team system: Docker, Kong, gRPC, Redis, Postgres"><br>Conductor itself (team): 14 Docker services, an AI agent loop.

**Outcome:** Libretto is live at 499team1.com; its demo runs on mock data only.

<kbd>↗ open live</kbd> [499team1.com](https://499team1.com) · <kbd>↗ open</kbd> [Libretto repo](https://github.com/KitheK/libretto) · <kbd>↗ open</kbd> [Canvas test server](https://github.com/KitheK/499-Group-1-Canvas)

</details>

<details><summary><b>CodeSweep: real footage</b> <kbd>▸ expand</kbd></summary><p align="center"><img src="assets/codesweep/codesweep-see.gif" width="100%" alt="teach it to see"></p><p align="center"><a href="assets/codesweep/clip-sim.gif"><img src="assets/codesweep/tile-sim.jpg" width="49%" alt="sim"></a>
<a href="assets/codesweep/clip-stage.gif"><img src="assets/codesweep/tile-stage.jpg" width="49%" alt="stage"></a>
<a href="assets/codesweep/clip-teach.gif"><img src="assets/codesweep/tile-teach.jpg" width="49%" alt="teach"></a>
<a href="assets/codesweep/clip-prize.gif"><img src="assets/codesweep/tile-prize.jpg" width="49%" alt="prize"></a></p></details>

<details>
<summary><b>What I built</b>: CodeSweep <kbd>▸ expand</kbd></summary>

**CodeSweep turns a retired Roomba into a coding robot for classrooms.** Kids snap Blockly blocks (or write Python) and the real robot drives; they can teach it an object, which becomes a variable they code with.

**My role:** Built the computer vision, the in-browser object recognition that turns taught objects into code variables. Repo lead on the BC Hacks 2026 team, also handling planning, automation and the phone camera link (54 of 187 commits, merges included).

**What I built**
- **Built the computer vision.** Ran the models in the browser: MobileNet v2 (alpha 0.5, lighter and faster on device) limited to a fixed list of classroom objects (water bottle, cup, book, backpack, pencil case), and YOLOv8n through onnxruntime to draw boxes round hand-held targets on the phone camera. When a classroom object is recognised, the level's track goal switches to it, and dropping stale frames keeps the camera preview snappy.
- **Planned the build:** one diagram split into twelve workstreams, turned into GitHub issues by a script I wrote.
- **Set up the automation:** GitHub Actions that keep diagram, plan and code in sync, plus AI review and build agents.
- **Built the phone camera link:** a capture page streaming 224 px frames, and a Node relay carrying them to the browser over HTTPS.
- **Added play-page features:** the Free play tutorial, code replay and Roomba songs.

**Stack:** <img src="assets/stack-codesweep.svg" width="768" height="24" alt="CodeSweep stack: React, TypeScript, Blockly, MediaPipe, YOLOv8, Node, ESP32-S3 with ESP-IDF, GitHub Actions">

**Outcome:** **1st Place Overall, BC Hacks 2026.** Recognition runs in the browser, with no cloud and nothing stored.

<kbd>↗ open</kbd> [Repo](https://github.com/KitheK/Code-Sweep) · <kbd>↗ open</kbd> [Devpost](https://devpost.com/software/code-sweep)

</details>

<p align="center"><sub>
<b>Also</b> · <a href="https://github.com/KitheK/Alfred-Financial-Intelligence">Alfred</a>, a finance agent that spots duplicate SaaS charges and negotiates the renewal ·
<a href="https://kithek.github.io/fsae-ev-endurance-map/">FSAE endurance map</a> ·
<a href="https://github.com/UBCO-Motorsports/Dyno-Project">UBCO Motorsports Dyno</a><br>
Now: COSC 407 · GISC 380 · MATH 220 · MATH 319, UBC Okanagan
</sub></p>

<p align="center"><img src="assets/ascii-snake.svg" width="100%" alt="An ASCII snake eating ASCII drawings of the car, the map pin, the robot, the chat window and the dyno gauge, with a score counter"></p>

<a href="https://github.com/KitheK"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/KitheK/KitheK/output/hud-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/KitheK/KitheK/output/hud-light.svg">
  <img alt="ASCII telemetry HUD: contributions, active days, a 52-week sparkline, languages as block bars, a streak monitor and a terminal readout of recent repos" src="https://raw.githubusercontent.com/KitheK/KitheK/output/hud-light.svg" width="100%">
</picture></a>

<p align="center"><sub><kbd>↗ open profile</kbd> click the telemetry to open github.com/KitheK</sub></p>

<details open>
<summary><b>Activity graph</b></summary>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/KitheK/KitheK/output/snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/KitheK/KitheK/output/snake-light.svg">
  <img alt="Activity graph: a snake crossing the contribution calendar; the days with contributions are filled in cyan, darker for busier days" src="https://raw.githubusercontent.com/KitheK/KitheK/output/snake-light.svg" width="100%">
</picture>
</details>


<p align="center"><sub>
Ornament after three plates only, drawn in the project-card style: E. Mulier, <i>Lettres et Enseignes</i> p.01 (the title page and its illuminated L);
A. Mucha, <i>Documents décoratifs</i> pl.12 (the ringed, arched panel) and pl.30 (pods, whiplash stems, blossoms).
Headings set in Libretto Paléologue, drawn as outlines. Maps © OpenStreetMap contributors.
</sub></p>

<p align="center"><img src="assets/frame-bottom.svg" width="100%" alt=""></p>
