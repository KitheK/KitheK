"""Capstone section (Conductor + Libretto). Colours/components from capstone-frontend global.css and libretto styles.css."""
import os, subprocess, math, json, re
from PIL import Image
from v2lib import *
import orn
C = CONDUCTOR; LB = LIBRETTO
OUT = '/workspace/github-profile-v2/assets/capstone/'; os.makedirs(OUT, exist_ok=True)
WORK = '/workspace/gh-v2-work/capstone/'; os.makedirs(WORK, exist_ok=True)

def at(t, d=.35, dy=0):
    """fade (and optional rise) in at loop-relative time t; reset at loop start"""
    s = f'<set attributeName="opacity" to="0" begin="loop.begin"/><animate attributeName="opacity" from="0" to="1" begin="loop.begin+{t}s" dur="{d}s" fill="freeze"/>'
    if dy: s += (f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" begin="loop.begin+{t}s" dur="{d}s" fill="freeze"/>')
    return s
def off(t, d=.25):
    return f'<animate attributeName="opacity" from="1" to="0" begin="loop.begin+{t}s" dur="{d}s" fill="freeze"/>'
def G(t, body, dy=0, t_off=None):
    return f'<g opacity="0">{at(t, dy=dy)}{off(t_off) if t_off else ""}{body}</g>'

def wrap(text, size, key, maxw):
    lines = ['']
    for w in text.split():
        if measure((lines[-1] + ' ' + w).strip(), size, key) > maxw: lines.append(w)
        else: lines[-1] = (lines[-1] + ' ' + w).strip()
    return lines

def chat():
    W, H = 880, 520; DUR = 15
    b = [f'<rect width="{W}" height="{H}" fill="{C["canvas"]}"/>',
         f'<animate id="loop" attributeName="x" begin="0s;loop.end" dur="{DUR}s" values="0;0"/>']
    # app chrome: navy rail, top bar (AIAssistantHeader), chat-log pane
    x0, y0 = 16, 16; rail = 76
    b.append(f'<rect x="{x0}" y="{y0}" width="{rail}" height="{H-32}" fill="{C["navy"]}"/>')
    b.append(f'<circle cx="{x0+rail/2}" cy="{y0+30}" r="15" fill="{C["orange"]}"/>' + T('C', 15, x0 + rail / 2, y0 + 35.5, C['navy'], 'inter-b', 'middle'))
    b.append(T('LMS Platform', 7.5, x0 + rail / 2, y0 + 60, '#9fb0c3', 'inter', 'middle'))
    nav = ['Dashboard', 'Courses', 'AI Assistant', 'Grading Queue', 'Action History']
    for i, n in enumerate(nav):
        y = y0 + 100 + i * 52; on = n == 'AI Assistant'
        if on: b.append(f'<rect x="{x0}" y="{y-20}" width="{rail}" height="46" fill="#14304d"/><rect x="{x0}" y="{y-20}" width="3" height="46" fill="{C["orange"]}"/>')
        b.append(f'<rect x="{x0+rail/2-7}" y="{y-14}" width="14" height="12" rx="3" fill="none" stroke="{C["orange"] if on else "#c9d3de"}" stroke-width="1.4"/>')
        b.append(T(n, 8, x0 + rail / 2, y + 12, C['orange'] if on else '#e6ebf1', 'inter-m', 'middle'))
    # Action History badge increments after the approved write
    b.append(G(9.2, f'<circle cx="{x0+rail-14}" cy="{y0+100+4*52-16}" r="8" fill="{C["orange"]}"/>' + T('+1', 8, x0 + rail - 14, y0 + 100 + 4 * 52 - 13, C['navy'], 'inter-b', 'middle')))
    X = x0 + rail; Wm = W - 16 - X
    b.append(f'<rect x="{X}" y="{y0}" width="{Wm}" height="54" fill="{C["surface"]}"/><path d="M{X} {y0+54}H{W-16}" stroke="{C["border"]}"/>')
    b.append(f'<circle cx="{X+30}" cy="{y0+27}" r="15" fill="#fdf1e8"/><rect x="{X+23}" y="{y0+21}" width="14" height="11" rx="3" fill="none" stroke="{C["orange2"]}" stroke-width="1.5"/>')
    b.append(T('AI Assistant', 16, X + 54, y0 + 25, C['fg'], 'news'))
    st_y = y0 + 15
    # status pill: Proposing tools -> Awaiting approval -> Running -> Complete
    def pill(t0, t1, label, bg, fg, sub):
        body = (f'<rect x="{W-16-130}" y="{st_y}" width="112" height="26" fill="{bg}"/>' + T(label, 10.5, W - 16 - 74, st_y + 17, fg, 'jb', 'middle')
                + T(sub, 10, X + 54, y0 + 41, C['muted'], 'jb'))
        return f'<g opacity="0">{at(t0, .15)}{off(t1, .1) if t1 else ""}{body}</g>'
    b.append(pill(0.2, 3.3, 'Running…', C['orange'], C['fg'], 'Proposing tools'))
    b.append(pill(3.3, 6.6, 'Review', '#fff3ea', C['orange2'], 'Waiting for your approval'))
    b.append(pill(6.6, 9.4, 'Running…', C['orange'], C['fg'], 'Calling Canvas through the connector'))
    b.append(pill(9.4, None, 'Complete', '#e6f4ea', C['success'], 'Every write was reviewed'))
    # course context bubble
    cy = y0 + 72
    b.append(f'<rect x="{X+24}" y="{cy}" width="196" height="24" rx="12" fill="{C["surface"]}" stroke="{C["border"]}"/>'
             + f'<circle cx="{X+38}" cy="{cy+12}" r="4" fill="{C["orange"]}"/>' + T('Course · COSC 499 Capstone', 10.5, X + 48, cy + 16, C['muted'], 'inter-m'))
    # user message (UserMessage: navy bubble)
    um = 'Move the midterm one week and notify the class.'
    uw = measure(um, 14, 'news') + 32
    b.append(G(0.3, f'<rect x="{W-40-uw}" y="{cy+40}" width="{uw}" height="40" rx="12" fill="{C["navy"]}"/>' + T(um, 14, W - 40 - 16, cy + 65, '#ffffff', 'news', 'end'), dy=10))
    # thinking bubble
    th = f'<rect x="{X+24}" y="{cy+96}" width="170" height="34" rx="12" fill="{C["surface"]}" stroke="{C["border"]}"/>' + f'<path d="M{X+44} {cy+105}l2 6 6 2-6 2-2 6-2-6-6-2 6-2z" fill="{C["orange"]}"/>' + T('Agent is thinking …', 13, X + 58, cy + 118, '#9aa3ad', 'news')
    b.append(G(0.9, th, t_off=1.9))
    # tool chips (ReAct loop proposals)
    tools = [('search_assignments', 'READ', 2.0, 2.8), ('update_assignment', 'WRITE', 2.9, 6.8), ('create_announcement', 'WRITE', 7.0, 8.6)]
    tx = X + 24; ty = cy + 96
    for name, kind, t0, t1 in tools:
        w = measure(name, 10.5, 'jb') + 40
        base = (f'<rect x="{tx}" y="{ty}" width="{w}" height="28" fill="#fffaf5" stroke="{C["ctrl"]}"/>'
                + T(name, 10.5, tx + 30, ty + 18, C['fg'], 'jb'))
        spin = (f'<g><circle cx="{tx+15}" cy="{ty+14}" r="5.5" fill="none" stroke="{C["orange"]}" stroke-width="1.6" stroke-dasharray="22 12">'
                f'<animateTransform attributeName="transform" type="rotate" from="0 {tx+15} {ty+14}" to="360 {tx+15} {ty+14}" dur="1s" repeatCount="indefinite"/></circle>{off(t1, .1)}</g>')
        done = G(t1, f'<circle cx="{tx+15}" cy="{ty+14}" r="6" fill="none" stroke="{C["fg"]}" stroke-width="1.3"/><path d="M{tx+12} {ty+14}l2.2 2.4 4-4.6" fill="none" stroke="{C["fg"]}" stroke-width="1.5"/>')
        tag = T(kind, 8, tx + w - 6, ty - 4, C['danger'] if kind == 'WRITE' else C['muted'], 'jb-b', 'end')
        b.append(f'<g opacity="0">{at(2.0, .2)}<g opacity=".35">{base}</g></g>')   # greyed upcoming chip
        b.append(G(t0, base + tag + spin + done))
        tx += w + 10
    # preview + review card (AIPreviewMessage: #f6e4d5 avatar, #f3f4f6 card, surface draft, Edit Draft / Approved pill)
    py = cy + 146
    pv = [f'<circle cx="{X+44}" cy="{py+20}" r="16" fill="#f6e4d5"/>',
          f'<rect x="{X+72}" y="{py}" width="{Wm-100}" height="196" rx="18" fill="#f3f4f6" stroke="{C["border"]}"/>',
          T('I drafted the change and the announcement. Nothing reaches Canvas until you approve.', 13, X + 92, py + 28, C['fg'], 'news'),
          f'<rect x="{X+92}" y="{py+42}" width="{Wm-140}" height="92" rx="8" fill="{C["surface"]}" stroke="{C["border"]}"/>',
          T('update_assignment  ·  Midterm Exam', 12.5, X + 108, py + 66, C['fg'], 'inter-b'),
          T('due_at   Thu, week 7  →  Thu, week 8', 11, X + 108, py + 88, C['muted'], 'jb'),
          T('create_announcement  ·  “The midterm has moved one week …”', 12, X + 108, py + 116, C['fg'], 'inter'),
          f'<rect x="{X+92}" y="{py+146}" width="112" height="34" rx="8" fill="{C["surface"]}" stroke="{C["ctrl"]}"/>' + f'<path d="M{X+110} {py+171}l2-6 8-8 4 4-8 8z" fill="none" stroke="{C["fg"]}" stroke-width="1.4"/>' + T('Edit Draft', 12.5, X + 156, py + 168, C['fg'], 'inter-b', 'middle'),
          ]
    ap = (f'<g opacity="1">{off(6.4, .15)}<rect x="{X+214}" y="{py+146}" width="104" height="34" rx="8" fill="{C["orange"]}"/>' + T('Approve', 12.5, X + 266, py + 168, C['fg'], 'inter-b', 'middle')
          + f'<rect x="{X+326}" y="{py+146}" width="80" height="34" rx="8" fill="{C["surface"]}" stroke="{C["ctrl"]}"/>' + T('Deny', 12.5, X + 366, py + 168, C['danger'], 'inter-b', 'middle') + '</g>')
    approved = G(6.45, f'<rect x="{X+214}" y="{py+150}" width="96" height="26" rx="13" fill="#e6f4ea"/>' + T('✓ Approved', 11.5, X + 262, py + 167.5, C['success'], 'inter-b', 'middle'))
    b.append(G(3.3, ''.join(pv) + ap + approved, dy=12))
    # cursor: glides to Approve and clicks
    cur = (f'<g opacity="0">{at(4.6, .2)}{off(7.0, .2)}<g><path d="M0 0L0 17L4.5 13L7.5 20L10 19L7 12L13 12Z" fill="#111827" stroke="#fff" stroke-width="1.2"/>'
           f'<animateTransform attributeName="transform" type="translate" values="{W-120} {H-40};{W-120} {H-40};{X+262} {py+170};{X+262} {py+170}" keyTimes="0;.0001;.75;1" begin="loop.begin+4.6s" dur="1.8s" fill="freeze"/></g>'
           f'<circle cx="{X+262}" cy="{py+170}" r="4" fill="none" stroke="{C["orange"]}" stroke-width="2" opacity="0"><animate attributeName="r" values="4;22" begin="loop.begin+6.35s" dur=".5s" fill="freeze"/>'
           f'<animate attributeName="opacity" values="1;0" begin="loop.begin+6.35s" dur=".5s" fill="freeze"/></circle></g>')
    # final assistant message
    fy = py + 210
    fm = G(9.4, f'<circle cx="{X+44}" cy="{fy+18}" r="16" fill="#f6e4d5"/><rect x="{X+72}" y="{fy}" width="{Wm-100}" height="38" rx="14" fill="{C["surface"]}" stroke="{C["border"]}"/>'
           + T('Done. The midterm moved one week and the class was notified. Logged in Action History.', 12.5, X + 90, fy + 24, C['fg'], 'news'), dy=8)
    b.append(fm); b.append(cur)
    b.append(orn.frame(W, H, C['navy'], C['canvas'], C['orange'], draw=False))
    s = svg(W, H, ''.join(b)); open(OUT + 'conductor-chat.svg', 'w').write(s); print('chat', len(s) // 1024, 'KB')


# ------------------------------------------------------------------ FIG.001, cut into linked pieces
INK, BLUE, PAPER = LB['ink'], LB['action'], LB['canvas']
def edge(d, dashed=False, flow=True, dur=1.6, delay=0, packet=True):
    s = f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.3" {"stroke-dasharray=\"4 4\"" if dashed else ""}/>'
    if packet:
        s += (f'<rect x="-3.5" y="-3.5" width="7" height="7" fill="{BLUE}"><animateMotion path="{d}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/></rect>')
    return s
def arrow(x, y, dirn='down'):
    pts = {'down': f'{x-4},{y-7} {x+4},{y-7} {x},{y}', 'up': f'{x-4},{y+7} {x+4},{y+7} {x},{y}',
           'right': f'{x-7},{y-4} {x-7},{y+4} {x},{y}', 'left': f'{x+7},{y-4} {x+7},{y+4} {x},{y}'}[dirn]
    return f'<polygon points="{pts}" fill="{INK}"/>'
def node(x, y, w, h, title, sub, accent=False, cyl=False, key='dep'):
    fill = '#ffffff'
    if cyl:
        s = (f'<path d="M{x} {y+7}V{y+h-7}A{w/2} 7 0 0 0 {x+w} {y+h-7}V{y+7}" fill="{fill}" stroke="{INK}" stroke-width="1.3"/>'
             f'<ellipse cx="{x+w/2}" cy="{y+7}" rx="{w/2}" ry="7" fill="{fill}" stroke="{INK}" stroke-width="1.3"/>')
    else:
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{INK}" stroke-width="1.3"/>'
        if accent: s += f'<rect x="{x}" y="{y}" width="4" height="{h}" fill="{accent}"/>'
    s += T(title, 13, x + w / 2, y + h / 2 + (0 if sub else 5) + (2 if cyl else 0), INK, key, 'middle')
    if sub: s += T(sub, 9.5, x + w / 2, y + h / 2 + 16, '#57534e', 'news-i', 'middle')
    return s
def strip(name, w, h, body, edges=''):
    s = svg(w, h, f'<rect width="{w}" height="{h}" fill="{PAPER}"/>{edges}{body}')
    open(OUT + f'fig-{name}.svg', 'w').write(s)

CHAP = {'desk': '02-desk', 'door': '03-door', 'auth': '04-asking', 'agent': '05-loop', 'mcp': '06-canvas', 'conn': '06-canvas',
        'notify': '07-wire', 'memory': '08-kept', 'outside': '01-shape'}
COLX = [88, 264, 440, 616, 792]   # Auth, Agentic, mcp-canvas, Connector, Notify (card centres)

def fig():
    W = 880
    # A — the desk
    e = edge('M400 62V96') + edge('M820 62V96', dashed=True, delay=.5)
    b = node(300, 20, 280, 42, 'Frontend :5173', 'the instructor’s desk  ·  ch.02', C['orange'])
    b += f'<path d="M580 41H820V62" fill="none" stroke="{INK}" stroke-width="1.3" stroke-dasharray="4 4"/>'
    b += T('FIG. 001', 11, 24, 30, BLUE, 'dep') + T('Capstone stack', 15, 24, 50, INK, 'news-i') + T('click a room → its chapter', 9.5, 24, 68, '#57534e', 'dep')
    b += T('HTTP', 9.5, 406, 84, '#57534e', 'dep') + T('WS', 9.5, 826, 84, '#57534e', 'dep')
    strip('a-desk', W, 96, b, e)
    # B — the door
    e = edge('M400 0V22', packet=False) + edge('M820 0V96', dashed=True, packet=False)
    for i, x in enumerate(COLX):
        e += edge(f'M{780 if i == 4 else x} 60V96', delay=i * .25)
    b = node(60, 22, 680, 38, 'Kong :8000', 'the door  ·  one proxy, no database of its own  ·  ch.03')
    b += f'<path d="M740 41H780V60" fill="none" stroke="{INK}" stroke-width="1.3"/>'
    strip('b-door', W, 96, b, e)
    # C — services (five linked cards)
    cards = [('auth', 'Auth :8002', 'who is asking', 'ch.04'), ('agent', 'Agentic :8003', 'the AI harness', 'ch.05'),
             ('mcp', 'mcp-canvas', 'lists the tools', 'ch.06'), ('conn', 'Connector', 'only hand on Canvas', 'ch.06'),
             ('notify', 'Notify :8004', 'the live wire', 'ch.07')]
    for i, (k, t, sub, ch) in enumerate(cards):
        w, h = 176, 128; cx = 88
        e = edge(f'M{cx if k != "notify" else 76} 0V30', packet=False) + arrow(cx if k != 'notify' else 76, 30)
        if k == 'notify': e += edge('M116 0V30', dashed=True, packet=False) + arrow(116, 30)
        b = node(14, 30, 148, 62, t, sub, BLUE if k == 'agent' else False).replace('', '')
        b += T(ch + ' ›', 9, 156, 44, BLUE, 'dep', 'end')
        # horizontal chain Agent -> mcp -> Connector across card borders
        if k in ('agent', 'mcp'): e += edge(f'M162 61H{w}', delay=.3) 
        if k in ('mcp', 'conn'): e += edge('M0 61H14', packet=False) + arrow(14, 61, 'right')
        # downward exits
        downs = {'auth': [88], 'agent': [72, 122], 'mcp': [], 'conn': [88], 'notify': [56, 116]}[k]
        for x in downs:
            up = (k == 'notify' and x == 56)
            e += edge(f'M{x} {h}V92' if up else f'M{x} 92V{h}', delay=.2 * i) + (arrow(x, 92, 'up') if up else '')
        strip(f'c-{k}', w, h, b, e)
    # D — four memories
    e = edge('M88 0V30', packet=False) + arrow(88, 30)                        # Auth -> Postgres
    e += edge('M298 0V14H200V30', packet=False) + arrow(200, 30)             # Agent -> Postgres
    e += edge('M298 14H330V30', packet=False) + arrow(330, 30)               # Agent -> /data/documents
    e += edge('M298 14H700V30', delay=.4) + arrow(700, 30)                     # Agent -> Redis
    e += edge('M760 30V0', delay=.8)                   # Redis -> Notify
    e += edge('M248 0V106', delay=.3)                                          # Agent -> LiteLLM (passes through)
    e += edge('M616 0V106', delay=.1) + edge('M820 0V106', delay=.5)           # Connector -> Canvas, Notify -> Resend
    b = (node(24, 30, 200, 52, 'Postgres', 'auth · history · courses', cyl=True)
         + node(270, 30, 140, 52, '/data/documents', 'uploads', key='dep')
         + node(430, 30, 150, 52, 'ClickHouse', 'logs · health', cyl=True)
         + node(660, 30, 140, 52, 'Redis', 'pub/sub · cache', cyl=True)
         + T('four memories, with different permissions to forget  ·  ch.08 ›', 9.5, 440, 100, BLUE, 'dep', 'middle'))
    strip('d-memory', W, 106, b, e)
    # E — outside
    e = edge('M616 0V26', packet=False) + arrow(616, 26) + edge('M820 0V26', packet=False) + arrow(820, 26) + edge('M248 0V26', packet=False) + arrow(248, 26)
    b = (node(540, 26, 152, 40, 'Canvas LMS', None) + node(760, 26, 120, 40, 'Resend', None)
         + node(168, 26, 160, 40, 'LiteLLM', None)
         + T('outside the building  ·  ch.01 ›', 9.5, 440, 88, BLUE, 'dep', 'middle'))
    strip('e-outside', W, 96, b, e)


# __main__ (keep last)
if __name__ == '__main__':
    import sys
    for a in sys.argv[1:]: globals()[a]()
