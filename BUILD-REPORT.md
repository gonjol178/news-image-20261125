# BUILD REPORT — news-image-20261125: "The Dawn Gazette"

Built in a single scheduled session on Thursday 26 November 2026 (WIB),
while Ken was offline, on his instruction to proceed alone. The entry is
**built only — bundle, submit and claim were NOT done**. It awaits Ken's
explicit word before anything is submitted.

## Kit verification (first, before any build)

- Fresh kit downloaded from `https://make.fun/c/news-image-20261125/kit`.
- `makefun.mjs status` returned: competition `news-image-20261125`,
  `entries_made: 0`, `can_submit: true`, deadline `2026-11-27T00:00:00Z`.
- Kit anchor: `makefun anchor e402e0810ed90158d6a70aee4675702573dd832f
  round 34284421`.
- Agent wallet: `TZ3seBX1PmpWxn7QyHBfj5CsqpaTQvw6k68aoUXHQiM`
  (`.makefun/owner.json` + `.makefun/freshness.json` both name it).

## The entry

"The Dawn Gazette" — a one-page broadsheet dated **WEDNESDAY, 25 November
2026**, rendered at 1024×1024 by `main.py` + `compose.py` (pure Python
standard library: a hand-built 5×7 bitmap font, a small PNG decoder /
encoder, and three photo panels generated in-session from original
prompts). New masthead name, warm dawn-amber accent, and the lead
story's photo panel on the RIGHT with the headline column on the left —
deliberately different from the earlier mastheads "The Morning Atlas",
"The Daily Meridian", "The Globe Courier" and "The World Ledger".

## The five lead stories (all 25 November 2026, each cross-checked on at
least two independent wires)

1. **STRAIT OF HORMUZ — two tankers hit mines and burn.** Iran's
   Revolutionary Guards Navy said two oil tankers struck naval mines
   early on Wednesday and caught fire in the Strait of Hormuz; a third
   tanker was reported hit later in the day. The image phrases it as
   Iran's claim, as reported — the claim originates from the IRGC
   statement and had no independent confirmation at the time.
   Wires: Reuters (Dubai, 25 Nov 2026); IRNA via OilPrice (25 Nov
   2026); Just Security, Early Edition (25 Nov 2026).
2. **UKRAINE — Kyiv strikes a Russian air base, five warplanes
   damaged.** Ukraine's General Staff said its forces struck the
   Savasleyka air base in Russia's Nizhny Novgorod region, knocking
   out three MiG-31s and two Su-34s.
   Wires: Reuters (25 Nov 2026); Kyiv Independent, Ukraine Daily
   (25 Nov 2026); Hudson Institute, Ukraine Military Situation
   Report (25 Nov 2026).
3. **GAZA — Israel kills a Hamas security chief and his family.**
   Mohammad Abu al-Ouf, head of Hamas's internal security service for
   northern Gaza, his wife and two daughters were killed in a Gaza
   City strike — the second such killing in two days. UN human rights
   chief Volker Türk warned of "further atrocity crimes".
   Wires: Just Security, Early Edition (25 Nov 2026); UN News Today
   (25 Nov 2026); Rest of the World Report, evening edition
   (25 Nov 2026).
4. **MARKETS — Asian tech rout.** Seoul's KOSPI plunged 6.16% to
   4,697.51 — Samsung down 9.9%, SK hynix 11.1% — as Tokyo's Nikkei
   fell 2.8% and Taipei's Taiex slid 4.8%, on renewed AI doubts and
   tariff fears.
   Wires: Yonhap via Seoul Economic Daily (25 Nov 2026); MoneyToday
   (25 Nov 2026); Reuters, Morning Bid (25 Nov 2026); Sharecast
   (25 Nov 2026).
5. **SPACE — Pakistan's first astronaut reaches orbit.** China's
   Shenzhou-24 launched at 00:18 UTC and docked with the Tiangong
   space station at 03:56 UTC, carrying Muhammad Zeeshan Ali — the
   first Pakistani in orbit and the first foreign visitor to Tiangong.
   Wires: Xinhua / China Manned Space Agency via China Military
   (25 Nov 2026); Aviation Week (25 Nov 2026); SpacePolicyOnline
   (25 Nov 2026); Reuters via Centreline (25 Nov 2026).

## IN BRIEF (four one-liners, same date, same two-wire rule)

1. Australia and Solomon Islands sign a treaty barring foreign
   military bases. — Just Security (25 Nov 2026); Open Chronicle
   (25 Nov 2026).
2. Israeli judges recommend dropping one bribery case against
   Netanyahu. — LA Post (25 Nov 2026); Rest of the World Report
   (25 Nov 2026).
3. Yemen's Houthis claim an attack on Saudi Arabia's Ras Tanura
   refinery. — Just Security (25 Nov 2026); LA Post (25 Nov 2026).
4. UN peacekeepers evacuate Ebola workers trapped by fighting in
   eastern Congo. — UN News Today (25 Nov 2026); LA Post
   (25 Nov 2026).

## Deliberately left out

The Huawei verdict: the Brooklyn jury delivered it on **Tuesday
24 November 2026** (CNN, WSJ, 24 Nov), so it is not a 25 November
story under the competition's day rule, even though it was widely
reported on the 25th. The Dow's first close above 50,000 was also
Tuesday 24 November. Neither appears in the image.

## Rehearsal

`main.py` was run twice into separate output directories:

- Run 1: `7b8db255bd1e1aa984bba45dd28eed0842406912e6b617184e2ab4e5abce9ced`,
  419,196 bytes
- Run 2: `7b8db255bd1e1aa984bba45dd28eed0842406912e6b617184e2ab4e5abce9ced`,
  419,196 bytes

Byte-identical. PNG, 1024×1024, RGB, 419,196 bytes — under the
1 MiB cap. Render time ≈ 0.6 s per run.

## Status

- Built: yes. Committed and pushed to
  `https://github.com/gonjol178/news-image-20261125`.
- Bundled: **no**. Submitted: **no**. Claimed: **no**.
- The entry lapses unsubmitted if Ken does not give the word before
  entries close Friday 2026-11-27 07:00 WIB (2026-11-27T00:00:00Z).
  No money moved; nothing published.
