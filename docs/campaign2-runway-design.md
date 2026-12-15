# Campaign 02: THE RUNWAY QUEEN — design / prototype
Status: draft, not wired to production. Preserves Campaign 1 and existing saves. 
Playable standalone preview: prototypes/campaign2-runway.html (sample four-person team, two simulated opponents; download and open HTML). No network or existing save modifications.

## Flow
Opening fashion-show cutscene → interactive tutorial (six sequential lessons, optional 3-step walk and pose practice, separate from scores) → fitting room → five synchronized runway rounds → public scoreboard after round 2 → finale → rank 3/2/1 reveal → rewards → Safe Zone → Black Room → next Academy.
Each round is one walk toward front of stage; no return walk. Each team runs simultaneously on its own device, server round barrier waits for every team to submit before the next walk. Solo uses AI; 2+AI and 3-human share identical rules.

## Wardrobe
One set of outfit + shoes per walk; five different outfits per team, no global exclusivity. Width in percentage points, speed and score multipliers:
| Outfit | Tier | Width | Score | Speed | Special |
|---|---|---:|---:|---:|---|
| First Impression | Basic A |42|0.90|1.00| widest |
| Elegant Muse | Basic B |38|0.96|1.00| smaller miss confidence loss |
| City Icon | Advanced A |32|1.08|1.15| late-show wow |
| Golden Hour | Advanced B |28|1.12|1.22| +4 on successful final pose |
| Midnight Couture | Beyond A |23|1.20|1.38| high risk |
| Diamond Empress | Beyond B |20|1.26|1.48| +4 wow in finale |
| Phoenix Rising | Signature A |24|1.14|1.30| +8 on perfect walk |
| The People's Queen | Signature B |26|1.10|1.25| fame above 50 widens gate |

## Lineup
5-member team: each once. 4-member team: each once in first four slots, finale is performer 1 or 2. Existing game starts with four members and eliminates one after Campaign 1; three-member team: all three first, round 4 repeats one member, finale repeats one of first two, nobody walks more than twice. This gives each team five scoring walks. No resurrecting eliminated contestants. SS/S preference: +3 width in slots 4–5 and -2 width in slot 1; other ranks neutral. Outfit difficulty and later slots give small wow bonus capped at 12 plus Diamond finale +4. Numbers are initial balance, subject to playtest.

## Walk
15 steps per walk. Centered green gate and bouncing marker. Walking skill (member s[3]), mentor runway, confidence (other[2]) affect gate/speed. Base gate 9–52% after subtracting 8 percentage points from listed nominal widths; speed bounded. Pre-turn cutscene shows member portrait, dialogue, effective initial width and speed, and colored modifier breakdown. On-time hit +10, one full bounce cycle without input freezes model and lowers confidence by 4 unless fame >=70 (other[0]); late hit in second cycle +9; miss or two cycles without input advances model +5 and reduces confidence by 6 (Elegant Muse 3). Hits restore confidence by 3. Show animated audience 10 signs. Perfect 10! only if all 15 steps earn 10; bonus +10, Phoenix extra +8. Score = rounded(sum steps × outfit multiplier + wow + perfect bonus + pose outcome), floor 0. No unlimited taps or retries. Prototype marker resets per step. Plan to test on real mobile and varying refresh rates.

## Mentor interventions
All interventions are selected and locked privately before a walk; no skill buttons or new interventions during a walk. Incoming attack begins on the first three steps, unless blocked by focus. Selection requires a server readiness barrier in the eventual multiplayer integration; only applied modifiers should be sent to the affected team, not rivals' private choices or attacker identity. The preview simulates an incoming attack in round 2.
Three own skills per campaign, each once: support (speed ×0.8 for next 5 steps), cheer (gate +8 percentage points for 5 steps), focus (clear active sabotage, restore initial confidence). Third skill is proposed by designer. Attack: each team once per campaign, choose rival who is currently walking; speed ×1.22 for next 3 steps. No stacking two incoming attacks at once; reject if target already affected, with no charge. Server should accept target + round + next-step boundary, synchronize effects before next step. If target has finished or has fewer than 3 steps left, reject without charge. Prototype attacks use simulated rival scores; actual event delivery not implemented. No targeting judges/posing.

## Final pose
At catwalk end, optional risk popup; skip preserves points. Acting (s[2]) adjusts vertical tracking gate. Drag/keyboard to keep moving muscle emoji inside band for 8 sec, with slower motion; show result feedback and synthesized applause/cheer or gasp. Light +8/-5 (62% tracking), dramatic +15/-9 (74%), full turn +25/-15 (84%). Wider band for high acting. Successful pose after perfect walk earns Super Perfect Walk label, not a separate bonus beyond pose and perfect bonuses. Golden Hour adds +4 on success. No return walk.

## Rankings and progression
At barrier after round 2 reveal both walks per team and cumulative totals, Perfect 10 badges. Keep later rounds private until final. Final reveal in rank 3→2→1 order, same suspense style as Campaign 1. Rewards stay 36k/30k/24k G; no inflation. Safe Zone = highest single walk score in each team (repeat performers do not have unfair total-score advantage); tie by perfect status, stable member ID. One protected member per team. Store server-computed safe IDs for this campaign only. Losing teams must nominate a different member; validation also applies to AI and timeout auto-picks. If a team has no eligible nominees in future seasons, define a separate rule before releasing; current roster sizes 3–4 always have alternatives. Campaign 2 should use Black Room exactly as Campaign 1 (including private brief/last plea and 15-second survivor reveal); then return to Academy with retained skills/fund, reset 2 class slots + 20 TP. Campaign 3 is not yet designed.

## Integration plan / save safety
Current V6.0 server has stage campaign, shots, round barrier and results, but uses photography for Campaign 2 and black() terminates at campaign >=2. Do not overwrite active old Campaign 2 rooms. Introduce per-room campaign variant/version set when entering the new Campaign 2 from Campaign 1; missing variant on an already-started Campaign 2 stays legacy. Store additive fields only: lineup per team, runway rounds (member ID, outfit ID, step outcomes, pose, effect usage), safe IDs, per-round readiness. Server computes score from validated step outcomes; don't accept arbitrary score. Event timing must be validated server-side; do not claim fully cheat-proof. Keep old shots/history and SQLite schema; extend history renderer for both event types. Add runway frontend route and server endpoints with no edits to Campaign 1 scoring, auctions, training, or old saves. Ensure rejoin doesn't duplicate reward, intervention, step or elimination. Coordinate with stability PR #1 (merge separately and rebase before integration). Test 2 humans + AI, 3 humans, solo, old/new saved rooms, timeout, interrupted requests, step/skill duplicate submission, and both AI/human judgment. Deploy only after review and backup.

## Tests performed for preview
- Node syntax check passed. Six assertions (valid lineup, duplicate outfit rejection, 15 perfect basic score, late is not perfect, Phoenix score, safe selection) passed.
- Chromium: intro/tutorial/fitting/5 walks, timed 5s pose, intermediate scoreboard, final score and safe zone display. Walk timing forced through test code; not a human timing/play-balance test. No page errors in that run.
- No production or multiplayer integration tests performed for this prototype. Sample roster only; 3/5 member lineups are design cases, not exposed in preview. Rival scores simulated at each walk completion, not live human sync. Basic 2D model and synthesized sound; not final audiovisual assets. Final scoreboard lists ranks in reverse order but not a complete suspense reveal; actual reward persistence and elimination not implemented.

## Preview revision 2
Visual member and outfit cards use stylized SVG art (not final game portraits). Already-assigned outfits are disabled and show round number. Six tutorial pages; pre-turn private selection; colored modifier breakdown; no in-walk skill buttons; sound cues and synthesized crowd; eight-second pose with success/failure feedback. Node syntax and Chromium checks passed: tutorial, four member cards, disabled duplicate outfits, one-use skills, 5-step effects expiry, focus blocks simulated attack, success/failure pose, five rounds, midpoint and Safe Zone. Timing accelerated/forced in test; actual audio quality and human difficulty not calibrated. No production integration.

## Preview revision 3 (supersedes earlier step and pose counts)
- 10 steps per walk, still five walks per team; two-second 2–1 countdown before first step of each walk, input disabled until GO. Perfect 10! now requires ten hits worth 10 each. AI samples ten steps too.
- All pose difficulties require at least 80% of the full eight seconds (6.4 seconds) in the green band; difficulty still differs by width and target movement. White 80% marker and green fill at threshold; final result only after the timer expires.
- Proposed mentor tiers: runway skill 81–85 unlocks B (+30% relative pose band width); 86–90 unlocks A (+50% relative width). 80 or lower does not unlock. Once per campaign, locked before turn; only affects that performer's pose and not the walk. Preview skill selectable in fitting room; production must read mentor profile on server. Width cap 72%.
- Midpoint and final scoreboards use 12 existing game portrait assets mapped by name from V6.0 index; the four sample members per team remain fixed for this prototype. Opponent scores are simulated, not live. Final reveal: countdown for rank 3, then rank 1 (rank 2 revealed with winner), then Black Room authority scene and detailed visual summary with three Safe Zones. Rewards and Black Room remain previews.
- Tested with Node syntax check and Chromium set_content (file navigation blocked): countdown input lock, 10-step completion, mentor thresholds and single use, 6400 ms pass and 6399 ms fail, 12 loaded photos at midpoint, five walks, final reveal and three Safe Zone cards, no page errors. Timing and scores partially injected, audio not listening-tested. Preview only; no production edits or saves.

## Preview revision 4
- Fitting starts with all five slots empty; choose member, choose outfit, confirm and move to the next slot. No duplicate outfit, first four members unique, finale from slots 1 or 2. Tutorial uses temporary lineup without populating real selection.
- Skill cards show numeric scores and colored grades (preview scale: SS >=90, S >=80, A >=60, B >=40, C below 40). Outfit factors distinguish easier green gate, harder red gate/speed and neutral effects against 24% gate/1x speed baseline.
- Full-width skill-lock/start buttons, centered responsive score HUD and full-width timing bar with expandable layout. Yellow timing zone after hesitation/+9/+5, green restored on +10. Ten progress cells show each step.
- Pose options and live pose screen have icons, green success points and red failure points with Thai score units. Golden Hour success bonus is included in displayed offer. Results show signed points in matching colors.
- Mid-show waiting members grayscale and faded. Repeat walks show explicit round numbers next to each score, retaining all actual original game portrait assets.
- Node syntax and Chromium 390px mobile viewport regression passed: empty sequential fitting, tutorial isolation, duplicate prevention, grade/factor cards, full-width lock, countdown, yellow recovery, expandable timing HUD, pose success/failure colors, six grayscale pending cards, repeat round labels, five walks, final reveal and three Safe Zones, no page errors. Some timing and scores injected; real multiplayer/audio/play-balance not tested. No production changes.

## Preview revision 6
- A persistent 90-second fitting deadline, warning color and tone at 30 seconds, faster cues in last ten seconds; preserve completed choices and fill missing slots at expiry. Finale confirmation launches directly.
- Outfit multipliers are now .95, .98, 1.05, 1.09, 1.16, 1.22, 1.10, 1.07; initial balance only. Ready icon replaces text. Pose countdown ring pulses in last three seconds; 80% / eight-second gate retained.
- Two rival-specific attack rights per campaign, one per opponent. Select both before locking a round if unused; counter shows remaining unselected rights. Names, colors and performer rank on buttons. +5 orange, +9 yellow, +10 green.
- V6 preview tested: Node syntax and Chromium 390px tests for deadline persistence, timeout completion, finale start, double target selection, permanent consumption and pose timer. Local integration candidate additionally passed four backend scenarios (3 human, 2 human+AI, legacy compatibility, lineup validation) and local HTTP static routes; full Chromium multiplayer integration was blocked/timed out. The integration candidate is not part of this preview PR. Production database mount/backup and actual Railway deployment not verified; do not merge as a finished multiplayer release.
