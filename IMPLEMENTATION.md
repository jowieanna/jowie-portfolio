# Jowie 2.0 — Implementation record

Source of truth: **Approved Design Baseline v1.2** (8 Dec 2026), design manifest digest
`1b092bc41983b981ea0487324f0f4e2a38605986ce2a65386fb05dc0e4578849`, read with Engineering Handoff v1.0
and the v1.1/v1.2 Change Record (the addendum wins where they differ). v1.1 and v1.0 stay frozen.

Branch: `jowie-2-implementation`. Nothing is deployed. `main` and the live site are untouched.

## Inputs verified before use
- 51/51 v1.2 design files match their sha256 manifest.
- 66/66 engineering-kit assets match `asset-manifest.json` (digest `5b29359b…6f667`).
- Fonts, wordmark path, icons, share images and image renditions are copied from the kit unchanged.

## Structure
| Path | What |
| --- | --- |
| `src/build.py` | Static generator, Python 3 standard library only. Run `python3 src/build.py`. |
| `src/content/site.json` | Content collections: `site`, `projects` (exactly three, in order), `gallery`, `lab` (empty at launch). |
| `src/content/*.sections.html`, `*.meta.json` | Case-study copy extracted word for word from the approved boards by `src/tools/extract_case_studies.py`. |
| `public/` | The site Vercel serves: HTML per route, `css/site.css`, `js/site.js` (12 KB gzipped), fonts, images, `og/`, icons, manifest. |
| `src/tools/serve.py` | Local preview server mirroring `vercel.json` (clean URLs, redirects, real 404). `python3 src/tools/serve.py 8080`. |
| `vercel.json` | `outputDirectory: public`, clean URLs, 301s from the 1.0 routes, cache headers. Preview deployments for this branch enabled 8 Dec 2026 with Jowie's approval. |
| `_legacy-1.0/` | Jowie 1.0 pages and original PNGs, moved, not deleted. Excluded from deployment by `.vercelignore` and the output directory. |

Routes: `/`, `/work/posa`, `/work/anime-after-hours`, `/work/work-force`, `404.html` (served with HTTP 404 for unknown routes, including under `/work/`).
Redirects: `/index.html` → `/`; `/posa(.html)`, `/anime-after-hours(.html)`, `/workforce(.html)` → their `/work/` pages (301).

## Engineering decisions (no design change)
1. **WOFF, not WOFF2.** Package installs are blocked here, so the kit's WOFF subsets ship (every current browser supports them). To switch: `pip install fonttools brotli && python3 make_webfonts.py woff2`, copy the `.woff2` files into `public/fonts/` and change the four `@font-face` URLs and two preloads. No substitute fonts were used.
2. **Wordmark.** Static marks (nav, intro h1, menu) use the kit's verified SVG outline via one inline `<symbol>`, with the two tittles as separate circles (the j-dot hops on copy). Path coordinates are rounded to 0.1 font unit (at most 0.015 px at 300 px) to cut 7 KB per page. The splash and footer eyes animate letter by letter, which one outline can't do, so they use live type with the same font build — the kit's verification shows live type and SVG agree within 1 px / 0.6 px.
3. **Desk compositions.** Each D8 range uses its own approved board coordinates (768, 1024, 1280, 1440, 1920), scaled to the width with container-query units. From 1440 to 1679 the 1440 desk stays at 1440 and centres. Mono labels never drop below 11 px; card body never below 15 px. *(Superseded for the hero desk by review correction 6 below.)*
4. **`/lab`.** No Lab page is designed and the handoff keeps it unlaunched, so `/lab` redirects temporarily (307) to `/#lab`. `og-lab.png` ships for when the page exists.
5. **Section bar below 1200.** Implemented from the R-Breakpoints rule (section name, progress line, "Sections ▾" list) at every width below 1200, stacked under the persistent nav per N1.
6. **Lightbox.** Gallery screens form one set; each lead image and in-text figure is its own set (Work Force's lead pair is a set of two). Single-image sets hide arrows, counter and dots. The dialog loads the WebP rendition. Below 900 the dialog stacks top bar / image / caption band so long captions never overlap the image.
7. **`og:image:alt`.** ID-Meta specifies POSA's only; the others follow the same pattern ("… case study by Jowie: …").
8. **Active section (N2).** The "first project title" is the first project's name row. Clicking About measures the About statement's natural position (the column is sticky).
9. **Page transitions.** Cross-document View Transitions (`@view-transition`) give the 240 ms cross-fade and the plate-to-hero morph where supported (Chromium, Safari 18.2+). Firefox navigates normally — no extra script was added for a fallback.
10. **Custom cursor and hover effects** run only with `(hover:hover) and (pointer:fine)`; the cursor also needs ≥ 900 px.

## Review corrections (Jowie, 8 Dec 2026, from the preview)
1. **Splash** — the home page is now detected by an attribute, not by URL path, and a browser that blocks sessionStorage still gets the splash (it can't remember the session there). Still once per session, and never under reduced motion.
2. **Hero** — the 768, 1024, 1280 and 1920 desks sat 92 px lower than approved, so the cards and availability line fell below the fold. They now start directly under the nav, as in the approved hero.
3. **Concept data tag** — removed from every image on the Work Force case study (lead pair, figures, lightbox) at Jowie's request. **This changes an approved decision, so it is to be recorded as a v1.3 change.** Kept for now pending confirmation: the tag on the home page and on the Work Force card in other pages' endings, and the words "Concept data" in the dashboard figure caption.
4. **About highlight** — now matches the approved boards: unlinked sentences carry the highlighter at rest; linked sentences are plain until lit, then take the 42% highlighter.
5. **Cursor and Selected Work hover** — the custom pink-dot cursor, the "Read the case study ↗" pill and the plate pan now run whenever a mouse is used, at any width (they were limited to 900 px and wider).

## Review corrections, round 2 (Jowie, 8 Dec 2026)
6. **Hero** — every width from 768 up now uses the approved 1440 hero composition, scaled uniformly with its text (as the baseline canvas shows it), capped at 1440 and centred. This replaces the separate 768/1024/1280/1920 desks. Below 768 the approved mobile hero is unchanged. Because the text scales too, the desk's smallest labels (12 px at 1440) drop below 11 px below about 1320 px wide (6.4 px at 768); that matches the approved canvas.
7. **Deal after the splash** — the cards deal in with the approved spring (a light overshoot) as the splash lifts. If the splash is skipped early, they deal straight away instead of being cancelled.
8. **About** — the resting pink highlight stays. Linked sentences no longer light up or dim the page on hover or tap; they are plain links that scroll to their project.
9. **Lab on touch screens** — the dots follow a dragging finger (the grid captures the drag, so the page doesn't scroll while a finger is on it), with a ripple where the finger lands. The first time the grid comes into view on a touch screen it does one slow sweep, and a "Touch and drag across the dots" hint shows until the first touch. Under reduced motion there is no sweep and no motion.

## Final correction pass (Jowie, 8 Dec 2026, from her phone)
10. **Splash** — the session is now marked as "seen" only after the splash has actually played in a visible page, not when it starts. In the Claude artifact preview, the chat's preview card loaded the home page first and used up the once-per-session splash; the preview build also plays it whenever the home page is opened from outside the site. On the real site it remains once per session.
11. **Lab on touch** — driven by touch events (non-passive, so the grid owns the gesture and the page doesn't scroll during a drag; scrolling outside the grid is unaffected). The brightening follows the finger continuously, using a wider radius on touch so it shows around the fingertip. The desktop hover is unchanged.
12. **Linked About sentences** — no underline at any width or on touch, matching desktop.
13. **Concept data pills** — removed from every Work Force image on the site: hero card, Selected Work, ending cards, case study, lightbox and the Work Force share image (re-rendered from the kit's own source with only the pill removed). The figure caption text in the case study is unchanged.

## Implementation addendum: Lab page and experiment map (Jowie, 8 Dec 2026)
An intentional, scoped expansion beyond v1.2. Everything else in v1.2 is unchanged.
- **Navigation action button:** "Get in touch" by default. It copies the email address, then reads "Email copied" for 1.6 s. Same style, position and size (a fixed minimum width, so the label swap doesn't move the nav). The mobile menu's email button shows "Email copied" after a successful copy.
- **Homepage Lab section:** the touch helper text is removed. The dot grid is now the **experiment map**: each published experiment owns one active dot (accent, slightly larger, with a slow breathing ring; still under reduced motion), placed by its slug so it stays put. Mouse hover or a tap shows the title and category; selecting the dot or its label opens the experiment. The section adds an "Explore the Lab →" link to `/lab` and, once experiments are featured, up to three of them. The pointer swell, touch-drag glow and ripple are unchanged.
- **`/lab` page (new):** the Lab nav link (desktop and mobile menu) now opens `/lab`, which is marked current there. The page has an intro and the full experiment map, then an editorial, asymmetric collection with mixed sizes and any image proportions, plus a category filter once there are two or more categories.
- **Empty state:** while there are no published experiments, `/lab` shows "The Lab is warming up", "Something interesting is taking shape.", the supporting text, "On my radar" with the line "Creative interests, emerging ideas and areas I'm curious to explore." and the eight categories, then "Come back soon. The interesting stuff is on its way." A slow wave keeps the grid quietly alive. It changes to the collection automatically with the first published entry.
- **Content:** `src/content/lab.json`, with publishing steps in `LAB.md`. The previous temporary `/lab` → `/#lab` redirect is removed.

## Splash root cause and permanent fix (8 Dec 2026)
**Root cause (two faults working together):**
1. The splash ended itself on any `scroll` event. Browsers and preview frames fire scroll events with no person involved — scroll restoration on reload, the viewer frame adjusting on load — so the splash could end the moment it appeared, on desktop and on phones.
2. "Seen this session" memory (sessionStorage, and in the preview window.name) could be used up without the visitor seeing anything: by the chat's preview card loading the page, by an earlier view in the same long-lived preview frame, or by the instant self-skip above.

**Fix:**
- Only trusted input ends the splash early: a click/tap, wheel or key press. Scroll events are ignored, and the page starts at the top while the splash plays.
- No "seen" memory. The splash plays on every fresh arrival at the home page: typed address, external link, new tab or reload. It doesn't play after a link inside the site or Back/Forward within it — an internal link leaves a 10-second hand-off note that the next page consumes, so stale state can never suppress a later visit. It never plays under reduced motion.
- The preview now runs exactly the same logic as the real site (the preview-only override is removed).
- Behaviour note: v1.0 said "first visit per session"; it is now "every fresh arrival, not internal navigation", so a reload replays it.

**Regression protection:**
- `src/build.py` refuses to build if the splash bootstrap, its script or styles go missing, if a "seen" memory comes back, or if scroll becomes a skip trigger again.
- `src/tools/regression.py` is the Playwright suite (421 checks): the splash on fresh visits at desktop and 320/375/390/430, surviving an automatic scroll, no replay after internal links or Back, replay on reload, skip, cards dealt, reduced motion. Also: the mobile caret, no underlines, Get in touch, theme, active nav, /lab, gallery, lightbox, no pills, and no overflow or console errors on every page at 17 widths × 2 themes.

## Splash, the actual root cause (8 Dec 2026, verified in the Claude artifact viewer)
The previous explanation (automatic scroll, "seen" memory) was real but did not account for what Jowie saw.
**Evidence from the rendered viewer, with font delivery slowed to match a slow connection:**
- The gate correctly decided to show the splash (257 ms).
- The splash was mounted (450 ms).
- Its 2.5 s timer ended it at 2958 ms.
- The live page was not on screen until loading finished (about 3.6 s).

At normal speed the same build shows the splash at 1–2 s. So on a slow connection the whole splash played before the page was visible, and the visitor landed straight on the homepage. Jowie's MiFi makes this the normal case for her.

**Fix:** the splash timeline now starts only after the page has fully loaded (window `load` and `document.fonts.ready`), plus two painted frames. Until then the night cover holds the screen and the cards wait. If nothing has loaded after 7 s, the splash is dropped and the page shows. The animation, timing, wordmark, glide and card deal are unchanged; only the start moment moved.

**Verified in the viewer:** with slow fonts, the cover shows at 1–4 s, the splash at 5–6 s, and the homepage with cards dealt at 7 s. At normal speed the splash shows at 1–2 s and the homepage at 3 s.

**Guards:** build.py checks that the splash waits for load. regression.py adds slow-load checks at 1440 and 390 (425 checks in total).

## Splash: starts immediately (8 Dec 2026, Jowie: "splash should start immediately one lands on the site")
Her device reported "started at 13.7s": the on-screen check never passed in her viewer, so the 12 s fallback started it. Waiting for fonts was the other delay.
- **No font dependency:** the splash wordmark is now the approved outline, exported per letter from the kit's own build script (`src/content/wordmark-letters.json`). It uses the same letter boxes, dots and animation as before, so nothing downloads before it can play.
- **Real site:** the splash starts on first paint (measured: on screen within 0.2 s with fonts and images held back 4 s). A tab opened in the background starts it when brought forward.
- **Inside a host frame (the Claude preview):** the host hides the page until its own loading is done and sends no "shown" signal. The splash starts when the browser reports the frame visible, or at the latest 1.5 s after load. The preview's review menu has a preview-only "Replay splash" button.

## Splash: waits until the page is on screen (8 Dec 2026, superseded above)
Jowie's diagnostic on her own device read "played: started 3.0s": the splash ran as soon as loading finished, but the Claude viewer was still hiding the loaded page, so it played unseen. Loaded is not the same as visible. The splash now also waits until the browser reports the page is actually on screen: Intersection Observer v2 `isVisible` (painted, unobscured, fully opaque, which also catches a host frame kept at opacity 0.001) where supported, otherwise in the viewport with the tab in front. There is a 12 s fallback for hosts that never report visible. Verified in the viewer with the frame held hidden for 5 s after load: the splash started at the reveal and played in full.

## Splash rule, confirmed by Jowie (8 Dec 2026)
Every fresh homepage document load shows the splash: first visit, reload, a new tab (typed, or a link opened in a new tab), a new session. Internal navigation in the same visit never does: a link from a case study or `/lab` back home, or Back/Forward. The internal-navigation note is kept per tab (in `window.name`), and links opened in a new tab or window don't leave one. The splash starts only once the page is loaded and painted, so slow fonts, images or network can't use it up. Only a deliberate click/tap, wheel or key press skips it.

## Mobile signature caret (8 Dec 2026)
On touch screens a blinking caret sits right after the footer wordmark ("jowie"). It is the same blush as the eyes, the same caret as the case-study sign-off, absolutely positioned so it never shifts layout, and static under reduced motion. Desktop is unchanged (no caret, eyes follow the pointer). The footer is always on night, so the caret reads in both themes.

## QA run (local build, Chromium 1440/390 etc.)
- **Responsive sweep:** 5 pages × 17 widths (320 … 2560, every breakpoint edge) × 2 themes — no horizontal overflow, no text under 11 px, no console errors (the 404 page logs its own expected 404).
- **Interactions (scripted):** splash on first visit only, ended by any key; first Tab lands on "Skip to content"; theme toggle, persistence, announcement; Copy email (clipboard, "Copied ✓" 1.6 s, live region); active section Work → About → Work → Lab → none; nav clicks land on target with the dot locked; linked-sentence highlight and dimming; tap-to-light pill on touch; mobile menu open/Esc/focus return/inert page; gallery end states and counter; lightbox open, ← → Home End Esc, focus trap, inert page, focus return; rail tracking.
- **Reduced motion:** no splash, no fade-in arming. **No JavaScript:** all content visible, links work.
- **Performance (emulated 4G, 4× CPU):** LCP 0.7–0.9 s, CLS ≤ 0.004. JS 12 KB gz, CSS 14 KB gz.

## Not verified here (needs real devices / a deploy)
- Safari and Firefox rendering (only Chromium is available in this workspace).
- VoiceOver (iOS, macOS) and NVDA passes; real touch gestures (swipe, pinch, swipe-to-close).
- Lighthouse scores (tool not installable here).
- Post-deployment: link-preview debuggers for the five share images; favicon / app icons in Chrome, Safari, Firefox, iOS and Android, light and dark, maskable preview; DNS, HTTPS and hosting for jowie.xyz; the 301 redirects on Vercel.

## Before merging to main
- Merging changes the Vercel output directory to `public/` — that is the production switch, and needs Jowie's explicit approval.

## Final bug-fix pass (8 Dec 2026, build 983f997)

**Splash — causes found and fixed**
- A reopened tab (navigation type `back_forward`) was treated as internal navigation and skipped the splash. Now only a fresh note written on `pagehide` by another page of this site (under 10 s old, and not a reload) skips it. Reload, a new tab, a reopened tab and a new session always show it.
- Inside a host frame (the Claude preview), a 1.5 s safety cap let the splash play while the viewer was still hiding the page on a slow or cold open. Browsers that report frame visibility (Intersection Observer v2) now start the splash when the page is revealed, with an 8 s cap. Browsers without that signal (iOS) start 1.5 s after load.
- The live site (not framed) is unchanged: it starts on first paint once the tab is in front.
- ~~Reduce Motion still turns the splash off.~~ Superseded below.

**Mobile footer**
- The pink caret after the "e" was removed from the markup and the styles. No replacement mark.
- On touch screens the two dots blink by themselves (`blinkTouch`, 3.2 s cycle). The desktop blink is unchanged.

**Reduce Motion (Jowie's decision, 8 Dec 2026, build 160e838)**: the splash and the footer's two-dot blink are part of the experience, so they now play whether Reduce Motion is on or off, on desktop and mobile. All other reduced-motion behaviour stays as it was, including the card deal after the splash (the cards simply appear) and the footer hop.

## Release candidate fixes (9 Dec 2026, approved by Jowie; no visual or design change)
- **Accessibility (F1–F3):** the case-study sign-off is announced ("Curious by nature." in a visually hidden span; the animated letters stay hidden from screen readers). The Previous/Next links and the homepage project cards take their accessible names from their visible text (WCAG 2.5.3 Label in Name).
- **Notes spacing:** `.sec p` was overriding the note's 28 px top margin, so notes touched the content above them. The 28 px top margin now applies (the space below notes is unchanged; a note the boards set to `margin-top:0` stays as it is).
- **Logo on the homepage:** clicking the wordmark while already on the homepage is internal navigation and no longer replays the splash. Reload, new tab and fresh visits still play it.
- **Rotation:** once the cards have dealt they stay put. Turning a phone to landscape (crossing 768 px) used to replay the deal, hiding the cards for about 2–3 s.
- **`/#posa` and other homepage section links from outside the site:** after the splash, the page now lands on the section instead of staying at the top.
- **Single-image viewer:** the "← → move" and "Swipe to move" instructions are hidden when there is only one image.
- **Not changed (by decision):** desk label sizes (F4, above); section spacing that comes word for word from the approved boards (`margin-bottom:0` on AAH "Key experiences" and Work Force "Field experience", and on the last section before each ending).
- **Engagement loop on small phones (Jowie's decision, 9 Dec):** below 400 px the Discover / Participate / Earn / Return steps sit in a 2×2 grid (the connector line is hidden there, since it can't join two rows), so the labels never touch. From 400 px up the approved single row is unchanged.

## RiderPass, the fourth project (Jowie, 14 Dec 2026)
A targeted addition. About, navigation, Lab, palette, type and the other case studies' content are unchanged.
- **Work list:** RiderPass comes first (`src/content/site.json`, id `rp`); the eyebrow reads "Selected work · 4" and the other cards are renumbered 02–04.
- **Case study:** `/work/riderpass` from `src/content/riderpass.meta.json` and `riderpass.sections.html`, copy as Jowie supplied it. Facts follow the AAH pattern (Role, Contribution incl. AI-assisted development, Platform, Status, Year).
- **Endings:** prev/next and "n / 4" now follow the project list, so POSA's previous and Work Force's next are RiderPass.
- **Images:** from the RiderPass project files, converted to WebP + AVIF (`rp-*`). The card cover is the two phones from the RiderPass hero on its own forest background. Phone screens sit three to a figure (`.scr-row`), one lightbox set per figure; below 600 px they scroll sideways.
- **Walkthrough video:** `public/media/riderpass-walkthrough.mp4` is the original file, not re-encoded (H.264 High 1920×1080 30 fps, AAC, 68.8 s, 7.8 MB, moov at the front). Native controls, no autoplay, `preload="none"`, `playsinline`, a poster frame taken from the video at 35 s, and a direct link to the file. The vertical cut is kept in the project files only.
- **Local preview:** `serve.py` now answers byte-range requests, as Vercel does, so the video can seek locally.
- **Hero desk (Jowie, 14 Dec):** four project cards, one in each corner around the intro card. RiderPass (top left) and POSA (top right) now use the same card style, size and tilt as AAH and Work Force below, so the top and bottom pairs mirror each other. The intro card and availability line keep their places. On phones the hero stays intro-only (from main), so the cards show from 768 px up.
- **Work link (Jowie, 14 Dec):** Work in the nav and the mobile menu used to point at `/#work`, the top of the home page (the hero), so it never led into the work. It now links to the first project's case study (`/work/` + the first slug in `site.json`, currently RiderPass). The existing scroll handler only intercepts `/#…` links, so no script change was needed. Previous/Next keep their existing loop through all four projects.
