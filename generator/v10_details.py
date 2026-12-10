"""v10: recruiter-readable <details> sections for each project (README.md + README-alt.md).
Every claim is traced to the repos (git history / files) in NOTES.md, section 'v10 details'."""
import re, sys, os
R = '/workspace/github-profile-v2/'

def sec(summary, hook, role, built, stack, outcome, links, extra=None):
    b = [f'<details>', f'<summary><b>{summary[0]}</b>: {summary[1]} <kbd>▸ expand</kbd></summary>', '']
    b += [hook, '', f'**My role:** {role}', '', '**What I built**'] + [f'- {x}' for x in built] + ['']
    if extra: b += [extra, '']
    b += [f'**Stack:** {stack}', '', f'**Outcome:** {outcome}', '', links, '</details>']
    return '\n'.join(b)

import v10_stack as STK

def stack_img(key):
    """<img> of the project's stack-chip SVG (assets/stack-<key>.svg), sized to its own pixels so chips stay about 22 px tall."""
    path, w, h, rows = STK.build(key)
    return f'<img src="assets/stack-{key}.svg" width="{w}" height="{h}" alt="{STK.STACKS[key][1]}">'

def cta(*items):
    return ' · '.join(f'<kbd>{k}</kbd> [{t}]({u})' for k, t, u in items)

# ---------------------------------------------------------------- Vehicle Model
VM_A = sec(('What I built', 'Vehicle Model'),
 "**A lap-time simulator for UBCO Motorsports' 2026 Formula SAE electric car.** Feed it a car spreadsheet and a track map; it predicts the lap and replays it on satellite imagery.",
 "Built and shipped end to end (36 of the repo's 38 commits), directing Cursor's AI coding agent for much of the code. A teammate added the tyre overlay.",
 ["**Extended an open-source engine.** Added an `fsae-6dof` car to the C++ [fastest-lap](https://github.com/juanmanzanero/fastest-lap): EV motor, regen, aero, heating tyres, 18 unit tests.",
  "**Built the lap tooling.** Python turns Excel car and track workbooks into simulator input and solves the lap in three passes.",
  "**Built the live HUD.** Satellite map, a 3D car with turning wheels, and synced speed, throttle and brake traces.",
  "**Added Studio.** Upload a workbook, run the lap in the browser (Pyodide) and rank setups.",
  "**Deployed it** on Cloudflare Workers."],
 stack_img('vehicle'),
 "The default lap (FSAE Endurance 2026, 1,224.9 m) simulates at **102.16 s**: model output, not a measured lap. v1.0.0 shipped Nov 2026.",
 cta(('↗ open live', 'Live HUD', 'https://vehicle-model-v2.kithekisia.workers.dev/hud.html'), ('↗ open', 'Repo', 'https://github.com/KitheK/Vehicle-Model-V2'), ('⟳ orbit', '3D car', 'https://kithek.github.io/KitheK/site/car/')) + '\n')

VM_B = '\n'.join(['<details>',
 '<summary><b>Under the hood</b>: the physics, the track and the lap solver <kbd>▸ expand</kbd></summary>', '',
 "- **Car physics (C++).** Six degrees of freedom, four Pacejka tyres whose grip changes as they heat, ride-height aero, and an EV motor capped at 240 N·m low down and 80 kW above. 18 GoogleTest cases cover load transfer, regen and tyre heating.",
 "- **Track.** The official FSAE Electric 2026 Endurance map becomes a 449-segment workbook, meshed every metre, and a rigid (Kabsch) fit places it on Michigan International Speedway imagery.",
 "- **Lap solver.** `qss_lap.py` is an OpenLAP-style quasi-steady-state solve; `qss_channels.py` rebuilds throttle, brake, steering and tyre loads for the HUD.",
 "- **Honest scope.** The published lap uses a Python G-G table; the C++ `optimal_laptime()` is not yet a working FSAE run. Not modelled: unsprung mass, wishbone kinematics, battery state of charge, banking, elevation.",
 "- **Credits.** Engine: fastest-lap by Juan Manzanero (MIT). The 3D car is a third-party Assetto Corsa model; its licence is unverified.",
 '</details>'])

# ---------------------------------------------------------------- Dyno
DYNO = sec(('What I built', 'Dyno Project'),
 "**Software to bring a retired water-brake dynamometer back to life**, so UBCO Motorsports can test its EV motor's torque and power in the shop. The rig's maker and software are gone.",
 "Built most of the software and run the software side: planning, automation, and reviewing and merging pull requests (35 of 45 commits on `main`). Teammates wrote the first power, torque and limits code.",
 ["**Planned it.** One-hour GitHub issues and a delivery plan to the 11 January 2027 deadline, so new members can start fast.",
  "**Automated it.** An AI review agent and an overnight coding agent in GitHub Actions, plus a guardrail that stops laptop code opening serial or CAN ports.",
  "**Defined the log format** every run is written to, locked by tests.",
  "**Built the core** (Python): calibration, a run state machine and watchdog that force a safe command, a rig simulator, a tkinter operator window."],
 stack_img('dyno'),
 "**134 tests pass** (re-run 9 Dec 2026), against a simulator only. Nothing has run on the real rig yet; the first-spin and validation issues (#31, #47) are open.",
 cta(('↗ open', 'Repo', 'https://github.com/UBCO-Motorsports/Dyno-Project'), ('↗ open', 'Delivery plan', 'https://github.com/UBCO-Motorsports/Dyno-Project/blob/main/docs/delivery-plan.md')) + '\n')

# ---------------------------------------------------------------- Sierra
SIERRA = sec(('What I built', 'Sierra'),
 "**An Android app for hikers, runners and cyclists:** curated Vancouver routes on a live map, GPS activity recording and a community feed.",
 "Designed and built the whole app solo, end to end, in Java.",
 ["**Redesigned the UI.** Material 3 with light and dark themes; new home, routes, recording, profile and community screens.",
  "**Curated ten routes** (Seawall, Pacific Spirit, Lynn Canyon and more) as JSON with distance, time and difficulty, drawn on a Mapbox map.",
  "**Added route discovery** from my own Mapbox tilesets via the Tilequery API, cached in a Room database.",
  "**Built activity tracking:** GPS recording in a foreground service, and a profile with achievements and weekly stats.",
  "**Structured it** as MVVM with repositories: about 10,500 lines of Java."],
 stack_img('sierra'),
 "A complete app, shown in the demo video; its ten routes are on the live map page. No user numbers to report.",
 cta(('▶ watch', 'Demo video', 'https://drive.google.com/file/d/1FHsYZOYHw-GWAAX2CFp5hWni6GBf1viO/view'), ('↗ open', 'Repo', 'https://github.com/KitheK/Sierra'), ('↗ open live', 'All ten routes', 'https://kithek.github.io/KitheK/site/sierra/')) + '\n')

# ---------------------------------------------------------------- Conductor
CONDUCTOR = sec(('What I did on Conductor', 'COSC 499 capstone'),
 "**Conductor lets instructors manage Canvas courses in plain language** (\"move the midterm to next week and tell the class\") without student data reaching the AI model. Every change waits for the instructor's approval.",
 "Member of the UBC Okanagan capstone team. I wrote Libretto, the guide to how it works, and set up the team's shared Canvas test server.",
 ["**Wrote Libretto:** a nine-chapter manual with twelve figures on how the services, AI loop and privacy rules fit.",
  "**Made Conductor tryable in the page:** the real front end plus a mock backend I wrote, so visitors use it with no server and no real data.",
  "**Made a typeface,** Libretto Paléologue, an open-licensed Art Nouveau display face for the headings.",
  "**Built and published the site** (React, TypeScript, Vite, Vitest) on Cloudflare Pages at 499team1.com.",
  "**Set up the Canvas test server:** DigitalOcean deploy scripts and a repeatable seed script for test users and courses."],
 stack_img('conductor') + '<br>Conductor itself (team): 14 Docker services, an AI agent loop.',
 "Libretto is live at 499team1.com; its demo runs on mock data only.",
 cta(('↗ open live', '499team1.com', 'https://499team1.com'), ('↗ open', 'Libretto repo', 'https://github.com/KitheK/libretto'), ('↗ open', 'Canvas test server', 'https://github.com/KitheK/499-Group-1-Canvas')) + '\n')

# ---------------------------------------------------------------- CodeSweep
CODESWEEP = sec(('What I built', 'CodeSweep'),
 "**CodeSweep turns a retired Roomba into a coding robot for classrooms.** Kids snap Blockly blocks (or write Python) and the real robot drives; they can teach it an object, which becomes a variable they code with.",
 "Built the computer vision, the in-browser object recognition that turns taught objects into code variables. Repo lead on the BC Hacks 2026 team, also handling planning, automation and the phone camera link (54 of 187 commits, merges included).",
 ["**Built the computer vision.** Ran the models in the browser: MobileNet v2 (alpha 0.5, lighter and faster on device) limited to a fixed list of classroom objects (water bottle, cup, book, backpack, pencil case), and YOLOv8n through onnxruntime to draw boxes round hand-held targets on the phone camera. When a classroom object is recognised, the level's track goal switches to it, and dropping stale frames keeps the camera preview snappy.",
  "**Planned the build:** one diagram split into twelve workstreams, turned into GitHub issues by a script I wrote.",
  "**Set up the automation:** GitHub Actions that keep diagram, plan and code in sync, plus AI review and build agents.",
  "**Built the phone camera link:** a capture page streaming 224 px frames, and a Node relay carrying them to the browser over HTTPS.",
  "**Added play-page features:** the Free play tutorial, code replay and Roomba songs."],
 stack_img('codesweep'),
 "**1st Place Overall, BC Hacks 2026.** Recognition runs in the browser, with no cloud and nothing stored.",
 cta(('↗ open', 'Repo', 'https://github.com/KitheK/Code-Sweep'), ('↗ open', 'Devpost', 'https://devpost.com/software/code-sweep')) + '\n')

SECTIONS = dict(VM_A=VM_A, VM_B=VM_B, DYNO=DYNO, SIERRA=SIERRA, CONDUCTOR=CONDUCTOR, CODESWEEP=CODESWEEP)

def words(md):
    t = re.sub(r'<[^>]+>', ' ', md); t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t); t = re.sub(r'[*`]', '', t)
    return len(t.split())

def block(text_start, text_end, src):
    """slice src from the line starting with text_start to the line containing text_end (inclusive)"""
    i = src.index(text_start); j = src.index(text_end, i) + len(text_end)
    return i, j

def patch_readme(src):
    # Vehicle: The model -> VM_A ; The C++ -> VM_B ; The mapping and The modelling removed (folded into VM_B)
    def repl_details(src, summary_start, new):
        i = src.index(f'<details>\n<summary><b>{summary_start}'); j = src.index('</details>', i) + len('</details>')
        return src[:i] + new + src[j:]
    src = repl_details(src, 'The model</b>', VM_A)
    src = repl_details(src, 'The C++</b>', VM_B)
    # remove mapping + modelling (and the blank lines between them)
    for s in ('The mapping</b>', 'The modelling</b>'):
        i = src.index(f'<details>\n<summary><b>{s}'); j = src.index('</details>', i) + len('</details>')
        src = src[:i] + src[j:].lstrip('\n')
    src = repl_details(src, 'The Dyno Project</b>', DYNO)
    src = repl_details(src, 'How Sierra draws a map</b>', SIERRA)
    src = repl_details(src, 'How it works</b>', CODESWEEP)
    # Conductor: new section goes before the "Walk through Conductor" gallery
    k = src.index('<details>\n<summary><b>Walk through Conductor</b>')
    src = src[:k] + CONDUCTOR + '\n\n' + src[k:]
    return src

def patch_alt(src):
    """README-alt keeps its compact gallery <details>; the same text sections are added right after the matching gallery."""
    def after(marker, new):
        nonlocal src
        i = src.index(marker); j = src.index('</details>', i) + len('</details>')
        src = src[:j] + '\n\n' + new + src[j:]
    after('<details><summary><b>Vehicle Model: the pipeline', VM_A + '\n\n' + VM_B)
    after('<details><summary><b>Dyno Project: UBCO Motorsports', DYNO)
    after('<details><summary><b>Sierra: ten curated routes', SIERRA)
    k = src.index('<details>\n<summary><b>Walk through Conductor</b>'); j = src.index('</details>', k) + len('</details>')
    # the Walk-through details sits inside the 'Conductor: FIG. 001' details; put the Conductor text after that outer one
    j2 = src.index('</details>', j) + len('</details>')
    src = src[:j2] + '\n\n' + CONDUCTOR + src[j2:]
    after('<details><summary><b>CodeSweep: real footage', CODESWEEP)
    return src

if __name__ == '__main__':
    for k, v in SECTIONS.items(): print(k, words(v), 'words')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        a = open(R + 'README-v9-prev.md').read(); open(R + 'README.md', 'w').write(patch_readme(a))
        b = open(R + 'README-alt-v9-prev.md').read(); open(R + 'README-alt.md', 'w').write(patch_alt(b))
        print('written')
