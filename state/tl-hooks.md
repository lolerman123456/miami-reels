# TruLoader hook playbook (owner, Dec 18: "don't keep doing 'Picture this', test new hooks every video, check the page, see what gets views, adjust")

**The governing guide is `studio/stickadv/guides/truloader-engine.md`** (9 hook families with 64 examples, psychology, integration levels 0–5, script architecture, scoring). This file is the running log + what our numbers say. Log columns now include the hook family, the mechanism and the integration level.

Read this and `state/tlstats.md` (daily "TruLoader stats" workflow: Instagram @truloader views/reach/watch time per video; Facebook plays need the read_insights permission on the token, not granted yet) BEFORE writing a new script. Pick the opening style that has been used least lately among the ones performing well, and add a row to the log when the video is built.


## READ FIRST: what tl-65 showed (Jan 1, checked 2.4 h after posting)
tl-65 had 168 Instagram views at 2.4 h (tl-dashcam had 1,209 at 2.5 h). No copyright match, published normally. 43% left in the first 3 s (median of the older 3D videos: 25%) and the average viewer watched 10.6 of 34.4 s (31%; tl-split 75%, tl-nyc53 69%, tl-nolog 60%).
- Likely reason (not proven, about 150 viewers): line one gives the whole answer ("drop to 65, save $26"), so nothing is left to wait for, then about 8 s of math over two trucks driving side by side.
- So: line one states the plain rule or problem, and the key part of the answer (the number, the exception, the how) comes later. No "Here's an example" as line two. Something must go wrong or change on screen by second 4.
- Since the drawn style started (Dec 30) no video has passed 4,000 views and most are watched 41-48%. tl-eld8 (67%) and tl-sixteen (60%) held up: both are HOURS rules with an exception, like the big hits (tl-split, tl-nolog, tl-mile50, tl-pc). Money math holds worst (tl-65 31%, tl-paystates 32%).
- One post doesn't judge the realistic Robert look. Compare tl-dockpay and the next two first.

## What the numbers say so far (Instagram @truloader, Dec 8–18; young videos, small samples)
- 3D story videos hold viewers about 30 s on average vs ~10–15 s for meme clips.
- Best on-screen hooks name an OBJECT + a SURPRISING PAYOFF or a SPECIFIC NUMBER: "THIS LITTLE STICKER SAVES HOURS" (1,690), "THE SCALE SAID ONE THOUSAND OVER" (1,565), "THIS NUMBER TELLS FIREFIGHTERS EVERYTHING" (1,357), "HE SKIPPED ONE STEP AT 5 AM" (1,357).
- Weakest: vague or flat ones: "HE COULDN'T SEE THE CAR" (160), "NO CHAINS? THAT'S $1,000" (138), "A car cuts you off at 65 mph. Now what?" (162).
- 11 of the first 13 3D videos opened with "Picture this." That opening is now retired: at most 1 video in 6, never twice in a row.

## Opening styles to rotate (spoken first line; the on-screen hook can differ)
1. Sound / sense cue: "Hear that low rumble outside every truck stop at two in the morning?" (tl-idle)
2. Direct question to the driver: "Ever wonder why your fuel card got declined in Ohio?"
3. Bold number first: "Eight thousand dollars. That's what one habit costs a trucker every year."
4. You-POV, mid-action: "You're forty miles out, the check engine light comes on, and dispatch isn't answering."
5. Myth bust: "Most drivers think the scale only cares about gross weight. It doesn't."
6. Cold open on the payoff, then rewind: "He saved the load by doing the one thing nobody does. Here's how it started."
7. Overheard line / dialogue first: "'Just drop it at door four,' the guard says. Door four doesn't exist."
8. Challenge / quiz: "Bet you can't name what this little yellow sign on the trailer means."

## Log (newest last): video · on-screen hook · opening style / hook family · integration level · IG views after 48 h
| video | hook | style / family | views 48h |
|---|---|---|---|
| tl-decal | THIS LITTLE STICKER SAVES HOURS | picture-this | 1,690 |
| tl-weighstation | THE SCALE SAID ONE THOUSAND OVER | picture-this (you) | 1,565 |
| tl-tugtest | HE SKIPPED ONE STEP AT 5 AM | picture-a-place | 1,357 |
| tl-parking | THE NIGHT NO LOT HAD ROOM | picture-this (true story) | 1,312 |
| tl-gators | A TIRE CHUNK FLEW AT HER WINDSHIELD | picture-this | 1,290 |
| tl-bridge | THIS BRIDGE EATS TRUCKS | picture-this | 1,191 |
| tl-jackknife | HE SLAMMED THE BRAKES ON ICE | picture-this | 753 |
| tl-nozone | HE COULDN'T SEE THE CAR | picture-a-place | 160 |
| tl-chains | NO CHAINS? THAT'S $1,000 | picture-this | 138 |
| tl-placard | THIS NUMBER TELLS FIREFIGHTERS EVERYTHING | picture-this | (posted Dec 18) |
| tl-tape | THIS TAPE STOPS CARS FROM HITTING YOU | picture-this | (posted Dec 18) |
| tl-liftaxle | WHY ARE THOSE TRUCK WHEELS IN THE AIR | picture-this | (posted Dec 18) |
| tl-box | A TRUCKER GOT BORED AND CHANGED THE WORLD | picture-this (history) | (posted Dec 18) |
| tl-idle | THIS SOUND COSTS YOU $8,000 A YEAR | sound cue · Identity call + loss aversion · integration L3 | (rendering) |
| tl-banana | THIS REEFER KEEPS BANANAS WARM | contrarian strike (prediction error) · Contrarian strike · integration L1 (TruLoader on the phone only) | (rendering) |
| tl-house | SIX HOURS TO DRIVE SIX BLOCKS | results first (number pair) · Results first + open loop · integration L0 · voice Jett | (rendering) |
| tl-wind | 157 TRUCKS BLOWN OVER IN ONE YEAR | direct question (spoken) + number box · Direct question · integration L2 (TruLoader on Kayla's phone, not named) · voice Jett | (rendering) |
| tl-tvboard | THE FIRST LOAD BOARD WAS A TV | open loop / prediction error (app vs TV) · history · integration L4 (named once, Method D) · voice Jett | (rendering) |
| tl-kingpin | CALIFORNIA'S 40-FOOT TRAILER RULE | mistake warning (loss aversion) · Mistake warning · integration L1 (TruLoader on the dash phone) · voice Jett | (rendering) |
| tl-roofice | THIS ROOF SNOW CAN COST $1,500 | identity call / POV (directed attention) + money number · seasonal · integration L0 · voice Jett | (rendering) |
| tl-ifta | CHEAP-TAX FUEL DOESN'T SAVE THE TAX | contrarian / myth bust (belief stated, then denied) · integration L1 (TruLoader on the office laptop) · voice Jett | (rendering) |
| tl-skirts | WHY TRAILERS WEAR SKIRTS | direct question (curiosity about a common object) · integration L0 · voice Jett | (rendering) |
| tl-crossing | ONE ROAD. TWO CROSSINGS. WHICH ONE? | dialogue first · location puzzle · integration L0 · voice Echo | (rendering) |
| tl-gate | CALIFORNIA CAN FINE YOU FOR IDLING | money · Jett | (rendering) |
| tl-detour | THIS SHORTCUT COULD COST YOU $2,250 | money · Jett | (rendering) |
| tl-mansfield | THE BAR UNDER EVERY TRAILER | challenge / quiz · history payoff · integration L0 · Jett | (rendering) |
| tl-gladhands | WHAT HAPPENS IF YOU CROSS THESE | sound cue · integration L0 · Jett | (rendering) |
| tl-tread | WHY TRUCKERS KEEP A QUARTER | number first · object curiosity · integration L0 · Jett | (rendering) |
| tl-threelights | WHY TRUCKS HAVE 3 LIGHTS ON TOP | direct question · object curiosity · integration L0 · Jett | (rendering) |
| tl-break | YOUR 30-MINUTE BREAK ISN'T WHAT YOU THINK | myth bust · two-driver contrast · integration L0 · Jett | (rendering) |
| tl-doornum | THE NUMBER ON EVERY TRUCK DOOR | hidden in plain sight · object curiosity · integration L0 · Jett | (rendering) |
| tl-split | YOUR 10-HOUR BREAK CAN BE CUT IN TWO | permission (you can) · rule explainer · integration L0 · Jett | (rendering) |
| tl-triangles | YOU HAVE 10 MINUTES AFTER YOU BREAK DOWN | countdown / stakes · rule explainer · integration L0 · Jett | (rendering) |
| tl-redlight | STOPPED AT A RED LIGHT? YOU'RE STILL DRIVING | you + place + rule contrast (voice-dna top-5 pattern) · first video through the content-skills passes · integration L0 · Jett | (rendering) |
| tl-ca55 | IN CALIFORNIA, YOUR LIMIT IS 55 | you + place + number contrast (voice-dna) · rule explainer · integration L0 · Jett | (rendering) |
| tl-8sec | YOUR RIG NEEDS 8 SECONDS | your + object + number (math reveal) · rule explainer · integration L0 · Jett | (rendering) |
| tl-bunk | THERE'S A LAW ABOUT YOUR TRUCK BED | strange-fact curiosity · rule explainer · integration L0 · Jett | (rendering) |
| tl-belt | THEIR SEAT BELT IS YOUR PROBLEM | blame twist · rule explainer · integration L0 · Jett | (rendering) |
| tl-extinguisher | WHAT DOES 5 B:C MEAN? | object-in-hand mystery · rule explainer · integration L2 (phone + "one search across his load boards" before the last line) · Jett | (re-rendering with plug) |
| tl-straps | HOW MANY STRAPS DOES THIS NEED? | quiz · rule explainer (flatbed securement) · integration L2 (phone + line before the end) · Jett | (rendering) |
| tl-pushrod | TWO INCHES DECIDES YOUR BRAKES | tiny-detail number reveal · rule explainer (brake stroke) · integration L2 (phone + line before the end) · Jett | (rendering) |
| tl-adverse | THE LAW CAN GIVE YOU 2 MORE HOURS | gift + catch · rule explainer (HOS adverse conditions) · integration L2 (phone + line before the end) · Jett | (rendering) |
| tl-whisper | YOUR CDL HEARING TEST IS A WHISPER | weird-method reveal · rule explainer (DOT physical) · integration L2 (phone + line before the end) · Jett | (rendering) |
| tl-restart | 34 HOURS OFF RESETS YOUR WHOLE WEEK | number + payoff · rule explainer (34-hour restart, on-duty time) · integration L2 (phone + line before the end) · Jett · callouts + sfx (first) | (rendering) |

### Dec 27 (evening) review — what breaks 1.5k
Winners = clock/money/ticket rules drivers get wrong + state gotchas, with shares/saves (tl-split 502 shares / 562 saves). Trivia parts stall at ~1.5k with 0 shares. Blame hook (tl-belt) held only 13.8 s. Next builds: ~70% clock/money/state topics, 30–38 s, cheat-sheet end frame, share line + comment question in the caption. Full rules: truloader-engine.md "WHAT BREAKS THE 1.5K CEILING".
| tl-nolog | THIS TRUCKER DOESN'T NEED A LOGBOOK | permission ("it's legal") · clock rule explainer (short-haul exception, 150 air miles) · integration L2 (line + board before the end) · Jett · realism kit + flow camera + new trucks (first) | (rendering) |
| tl-coerce | "DRIVE OR LOSE THE LOAD" CAN BE ILLEGAL | overheard threat (dialogue) · clock/money rule explainer (coercion, 390.6) · integration L2 (line + board before the end) · Jett · realism kit + flow camera | (rendering) |
| tl-mile50 | MILE 51 CAN GET YOU A TICKET | exact spot + verdict · clock/ticket rule explainer (50-mile load check, 392.9) · integration L2 (line + board before the end) · Jett · realism kit + flow camera | (rendering) |
| tl-pc | 0 HOURS LEFT. YOU CAN STILL DRIVE. | paradox number · clock rule explainer (personal conveyance, 395.8 Q26) · integration L2 (line + board before the end) · Jett · realism kit + flow camera | (rendering) |
| tl-nyc53 | YOUR 53-FOOT TRAILER ISN'T LEGAL IN BROOKLYN | you + place + number · city gotcha / ticket rule (NYC DOT 4-15) · integration L2 (line + board before the end) · Jett · realism kit + flow camera + real NYC map | (rendering) |
| tl-perdiem | $80 A DAY. NO FOOD RECEIPTS. | money gift · money rule explainer (IRS per diem, Notice 2026-60) · integration L2 (line + board before the end) · Jett · realism kit + flow camera | (rendering) |
| tl-sixteen | YOUR 14-HOUR DAY CAN BE 16 | you + number that breaks a known rule · clock rule explainer (16-hour exception, 395.1(o)) · integration L2 (line + board before the end) · Jett · FIRST in the native 2.5D look | (ready, checked Dec 30) |
| tl-dashcam | 8.5 INCHES. IS YOUR DASH CAM LEGAL? | direct self-check question · ticket rule explainer (dash cam placement, 393.60(e)) · integration L2 (line + board before the end) · Jett · native 2.5D | (ready, checked Dec 30) |
| tl-eld8 | YOUR ELD DIED. YOU HAVE 8 DAYS. | emergency + deadline · clock rule explainer (ELD malfunction, 395.34) · integration L2 (line + board before the end) · Jett · native 2.5D | ONE TAKE, 0 cuts (ready, checked Dec 30) |
| tl-keeps | HOW MUCH OF THIS DOES HE KEEP? | number + "watch it happen" · money walk-through ($2,500 load, ATRI 2025 costs, 200 empty miles) · integration L2 (line + board before the end) · Jett · native 2.5D cartoon action | (ready, checked Dec 31) |
| tl-lobster | THE WAREHOUSE HANDED IT TO HIM | strange act stated plainly · true story ($400,000 lobster, fictitious pickup) · integration L2 · Jett · native 2.5D, action one notch calmer (9 spins, 143 sounds, 6 cuts) | (ready, checked Dec 31) |
| tl-ramp | YOUR BRAKES JUST QUIT. NOW WHAT? | "you are in it now, here is what to do" · driving situation (brake fade, runaway truck ramp) · integration L2 (line + board before the end) · Jett · native 2.5D, calmer action (127 sounds, 8 cuts) | (ready, checked Dec 31) |
| tl-paystates | THESE 5 STATES PAY THE MOST PER MILE | ranked countdown + this week · money map with a twist (most pay, few loads) · integration L2 (giant phone before the end) · Jett · native 2.5D, giant US map | (ready) |
| tl-dockpay | 6 IN 10 LONG DOCK WAITS NEVER GET PAID | plain number + how to get paid · money (detention, ATRI 2024: 75% billed, 55% of those paid) · integration L2 (phone + board mid-story) · Jett · first video with the realistic flat cast, calm camera | (ready, checked Jan 1) |
| tl-65 | 70 TO 65 MPH SAVES ABOUT $26 A DAY | do this, get that number · fuel math with a twist ($47 an hour for slowing down) · integration L2 (phone + board) · Jett · realistic flat cast, desert highway | (ready, checked Jan 1) |
| tl-rightturn | HOW DOES HE TURN RIGHT HERE? | quiz: A, B or C, 5-second timer, wrong answers played out, right one last · sky view driving · integration L1 (one line + phone) · Jett · realistic Robert, city corner | (ready, checked Jan 2) |
| tl-ridealong | HIS BREAK IS AT 65 MPH. LEGAL? | fact that sounds illegal, answer held until second 11 · hours rule with an exception + what breaks it · integration L2 (phone, whole team) · Jett · realistic Robert, two-seat cab, traffic stop, bunk, fuel stop | (ready, checked Jan 2) |
| tl-oldengine | THIS 2014 TRUCK CAN LOG ON PAPER | plain fact that sounds wrong, answer held until second 10 · logbook rule with an exception + the proof you must keep · integration L2 (phone, new loads by themselves) · Jett · realistic Robert, snowy traffic stop, old engine close-up, engine shop, small office | (ready, checked Jan 2) |
| tl-headon | HE'S IN YOUR LANE! WHAT DO YOU DO? (spoken: Pause! What should Robert do?) | quiz, opens on ONE first-person windshield take with a long scream, free loads on the dash phone, freeze + pause button, zoom out, rewind (test vs tl-rightturn: calm face + zoom out) · emergency, car in his lane, canyon road · integration L2 (broker's number on the load) · Jett · realistic Robert + Eddie, slow motion, two head-on crashes, one near miss | (ready, checked Jan 2) |
