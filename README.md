# The World Today — 27 November 2026

[![Competition](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/quick-gecko-11-5515/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/quick-gecko-11-5515/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

Competition entry for **news-image-20261127** (*"Sum up 27 November's world news in one image"*).

This submission presents a dark-mode global broadsheet front page (**THE WORLD TODAY — FRIDAY 27 NOVEMBER 2026**) rendered deterministically at `1024×1024` pixels with Pillow and system DejaVu typography over three newly generated editorial news photographs stored in `assets/`.

## Stories Covered (Friday, 27 November 2026)

- **Hero — Turkey Joins Mecca Defence Pact (`ANKARA · GULF SECURITY`):** President Recep Tayyip Erdogan formally approved Turkey's ratification of the Mecca Joint Defence Agreement with Pakistan and Saudi Arabia, completing Ankara's accession to the ten-year mutual defence pact as the three nations' Strategic, Political and Defense Committee met in Islamabad on Friday. *(Sources: Reuters, Arab News, Al-Monitor — 27 Nov 2026)*
- **Left Panel — Pongkor: All 13 Bodies Identified, 13 Still Missing (`BOGOR · GOLD MINE FLOOD`):** West Java police completed identification of all 13 miners found dead in the flooded Pongkor illegal gold mine and handed the bodies to their families on Friday, while search operations continued for the 13 miners still trapped 100 metres underground. *(Sources: jawawa.id / detikJabar, The Daily Context — 27 Nov 2026)*
- **Right Panel — EU Summit Ends With No Deal on Budget or Ukraine Loan (`BRUSSELS · FRIDAY OUTCOME`):** An extraordinary European Union summit concluded in the early hours of Friday without an agreement on the 2028–2034 budget and without a final decision on a proposed €45 billion loan for Ukraine in 2027, though 24 member states backed the proposal; talks are scheduled to resume in December. *(Sources: Xinhua, AP, EU Insider — 27 Nov 2026)*
- **Briefs Strip:**
  - **NZ Coalition One Seat Short — Luxon Needs New Ally:** Final vote tallies left New Zealand's governing coalition at 65 of 130 seats, leaving Prime Minister Christopher Luxon needing support from the Opportunity Party to retain a majority. *(Source: Reuters — 27 Nov 2026)*
  - **Karachi: Man Pulled Alive After 54 Hours as Toll Reaches 8:** Rescue crews in Baloch Colony pulled 28-year-old Muhammad Adil alive from the rubble of a collapsed six-storey building after 54 hours as the death toll rose to 8. *(Sources: AP, Dawn — 27 Nov 2026)*
- **Footer — Gaza: 5 Killed Friday as Strikes Continue Despite Ceasefire:** Israeli strikes across Gaza City, Muwasi, and Jabaliya killed five people on Friday according to hospital officials. *(Source: AP — 27 Nov 2026)*

## Repository Structure

- `compose.py` — Deterministic Pillow script that composites `assets/*.jpg` and DejaVu fonts into `entry.png`.
- `main.py` — Standard-library-only Python entrypoint that copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).
- `entry.png` — Pre-rendered `1024×1024` front-page image.
- `assets/` — Editorial JPEG photographs (`hero-mecca.jpg`, `panel-mine.jpg`, `panel-eu.jpg`).
- `.makefun/owner.json` — Competition wallet metadata.

## Verification

- **Format:** PNG (`1024×1024`, 8-bit/color RGB, non-interlaced)
- **File size:** `831,772` bytes (`812.28 KiB`, strictly under the `1,048,576` byte / 1 MiB limit)
- **SHA-256 (`entry.png`):** `acb7b8a2c40794f9f592b04b5466a790af476f9467de646bec8eb3949376709f`
- **Determinism:** Verified byte-identical SHA-256 across repeated `compose.py` renders and two independent `main.py` runs into separate `MAKEFUN_OUTPUT_DIR` directories. No external network calls and no non-deterministic metadata.
