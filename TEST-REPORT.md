# V6.0 — Test report

## 2 humans + AI
- `python test_two_ai.py`: PASS, two complete server-side scenarios (AI winner and AI loser), lobby capacity and host permissions, distinct color/avatar, scout privacy, live bid/counterbid, team completion, team training, private TP, synchronized 10 shots, nomination privacy, AI judgment, human winner permissions, reveal lock, next Academy, final result. Simulated clock and injected human shot scores; AI shot scores computed by server.
- `python test_two_ai_browser.py`: PASS, two isolated Chromium contexts, create/join/start, AI enters, auto ready, actual bid button, AI counterbid, PASS and SOLD. Network transport simulated through Python dispatcher. No page errors in this test.

## Regression: 3 humans
- `python test_multiplayer.py`: PASS, server full flow, three isolated browser contexts, bidding, Academy purchase, Private Class, campaign iframe bridge and round barrier, nomination, private judgment, final plea, survivor reveal, second Academy and saved-token rejoin. Injected scores and accelerated scene delays in tests.
- `python -m py_compile server.py` and `node --check multiplayer.js`: PASS.

## Limitations
No live LAN/WAN session or complete manual campaign play-through was tested. No human disconnect replacement; game can wait for absent human. Human minigame score remains client-computed; not cheat-proof. AI is rule-based and runs on API polling, not a background service. Campaign 2 uses existing photography prototype. AI difficulty not calibrated with human playtests. Solo UI preserved but no full solo regression in this release.
