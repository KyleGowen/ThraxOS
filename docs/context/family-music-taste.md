# Family music and chart taste

Assessed on 2026-08-01 and updated with owner-confirmed song selections on 2026-08-06. This is the canonical preference model for song-pack discovery and recommendation. It separates owner-confirmed preferences from signals inferred from the installed library; owning a pack does not by itself imply liking it.

## Recommendation policy

- Obtain every player's current difficulty evidence dynamically through `get-player-skill-levels`; this file intentionally stores no numeric skill ranges.
- Prefer charts whose meters use the ITG scale. When a candidate uses DDR X scale, label that scale prominently and warn that the displayed meters are not directly comparable to ITG meters or the dynamically inferred `stretchLevel`. Do not rank DDR X meters against an ITG stretch level without scale-aware evidence. If an approximate conversion is useful for initial screening, label it as a rough, chart-dependent estimate rather than a verified fit.
- Keep dynamic difficulty evidence separate from musical taste. Played songs and scores do not establish preference.
- Favor songs with nostalgia, memorable melodies, energetic tempo, and charts whose patterns express the music well.
- Reject tracks with poor or inconsistent playback volume and badly shortened edits. A shorter edit is acceptable only when it sounds intentional and musically coherent.
- Treat dubstep and anime-focused music as mild negatives, not exclusions.
- Apply no household restrictions for profanity, sexual content, violence, or other lyrical subject matter; clean edits are not required.
- Favor real-pad play. Keyboard-oriented content is not a substitute for suitable dance charts.

## Kyle

### Musical priorities

**Core favorites:**

- 1980s music, especially synthpop and new wave
- modern pop
- house
- alternative rock
- ska
- video-game soundtracks

**Enjoys:**

- trance
- big beat and breakbeat
- metal
- drum and bass

**Owner-confirmed artists:** Little Big, Dua Lipa, Sofi Tukker, Chromeo, Pendulum, and Jamiroquai.

**Owner-confirmed song selections:** The Midnight's `SUNSET (Michael Cassette Remix)`, Elton John & Dua Lipa's `Cold Heart (PNAU Remix)`, and Dua Lipa's `Physical`. These were accepted from recommendations explicitly proposed for Kyle's musical taste.

No assessed genre is a categorical musical exclusion. Dubstep and anime-focused music are only mild negatives.

### Strong library examples

Owner-confirmed representative packs are the Anthem series, Ben Speirs packs, Tech-Bit Adventures, JBEAN packs, and 1980s material. The personally curated `Misc. Collected` pack is the strongest installed-library sample of Kyle's taste.

The curated pack includes substantial signals for synthpop/new wave, modern pop, classic trance, electronic and big-beat music, alternative rock, psytrance, and game soundtracks. Recurring artists include Infected Mushroom, Dua Lipa, Taylor Swift, Nobuo Uematsu, The Black Mages, The Midnight, The Weeknd, Franz Ferdinand, Justice, The Prodigy, and Jamiroquai. These artist and subgenre signals are observed examples, not a complete favorite-artist ranking.

DDR and ITG arcade-series packs are installed primarily for completeness and should not be treated as preference evidence.

### Chart preferences

- Prefer straightforward, skill-based charts rather than gimmick-driven charts.
- Do not recommend spins or gimmicks.
- Mines are annoying but not a deal breaker.
- Crossovers, streams, jumps, freezes, footswitches, and stamina patterns are acceptable when well executed and appropriately rated.

## Samantha

- Favors current Top 40 and pop.
- Owner-confirmed artists include Sofi Tukker and P!nk.
- Above & Beyond is also a representative artist, adding melodic trance and progressive electronic music to the broader pop, dance-pop, and house preference.
- No separate chart-technique restrictions are recorded.

## Eliza

- Owner-confirmed artists include Little Big, Dua Lipa, and P!nk.
- Owner-confirmed song selections include Elton John & Dua Lipa's `Cold Heart (PNAU Remix)` and Dua Lipa's `Physical`; both were accepted from recommendations explicitly associated with Eliza's Dua Lipa taste.
- Other representative artists and music include Taylor Swift, Katy Perry, Kesha, Karol G, Jennifer Lopez, and *KPop Demon Hunters*.
- The installed `K-Pop Demon Hunters` pack is for Eliza and is not evidence of Kyle's taste.
- No separate chart-technique restrictions are recorded.

## Shared-family fit

A recommendation does not need to serve all three people. Apply each player's current dynamic stretch evidence independently from the musical preferences recorded here. Explicit content is acceptable for family play.

## Assessment evidence

- **Observed 2026-08-01:** The two approved song roots contained 64 pack directories, approximately 5,119 song directories, and 24,572 `.sm`/`.ssc` files.
- **Observed 2026-08-01:** `Misc. Collected` contained 206 song directories; 199 yielded artist metadata in the read-only scan.
- **Owner-confirmed 2026-08-01:** `Misc. Collected` is personally curated and is the best library sample of Kyle's taste.
- **Owner-confirmed 2026-08-01:** DDR and ITG packs are retained for completeness; `K-Pop Demon Hunters` is for Eliza.
- **Owner-confirmed 2026-08-03:** Eliza and Kyle both like Little Big and Dua Lipa; Samantha and Kyle both like Sofi Tukker; Kyle likes Chromeo, Pendulum, and Jamiroquai; Samantha and Eliza both like P!nk.
- **Owner-confirmed 2026-08-06:** Accepting recommendation items 1, 2, and 4 confirms the proposed taste assignments: all three songs for Kyle, and the two Dua Lipa selections for Eliza.
- **Interpretation:** Pack names and simfile metadata were used as supporting signals only. The owner-confirmed statements above override library-derived inference.
