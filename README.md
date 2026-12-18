# Can I pack it

An offline-capable app that tells passengers whether an item may go in cabin baggage, hold baggage, or neither on flights from South Africa. Type an item or a brand (knife, Samsung Galaxy, biltong, Glock) and pick the closest match from the dropdown.

Rules were reviewed on 15 December 2026 from SAA, SACAA and IATA material. This is a prototype and not an official list. Every entry cites its source.

## What is in this folder

| Path | What it is |
| --- | --- |
| `docs/` | The finished app. GitHub Pages serves this folder. |
| `build.py` | Holds all items, rules, brands and synonyms. Run it to rebuild everything. |
| `template.html`, `matcher.js` | The page and the closest-match search. |
| `make_icons.py` | Draws the app icons (needs `pip install pillow`). |
| `word_matrix.csv`, `word_matrix.json` | The word matrix: 905 terms mapped to 62 items. Free to reuse. |
| `test_matcher.js` | 63 search checks. Run `node test_matcher.js`. |

## Put it on phones

The app is a progressive web app. It needs to be served over HTTPS, then it installs like an app and works with no signal.

1. Publish the `docs/` folder. On GitHub: Settings, Pages, Source Deploy from a branch, Branch `main`, Folder `/docs`, Save. The address is `https://YOUR-USERNAME.github.io/Can-I-pack-it/`. GitHub Pages on a private repository needs a paid GitHub plan, otherwise make the repository public. Netlify and Cloudflare Pages also work: set the publish folder to `docs`.
2. Open the address on a phone.
   - **Android (Chrome):** tap Install app on the page, or the browser menu, then Install app.
   - **iPhone (Safari):** tap Share, then Add to Home Screen.
3. Open it once with a signal. After that it works offline.

## Change the rules or add words

1. Edit the `item(...)` entries in `build.py`. Each rule needs a source key from `SOURCES`.
2. Run `python3 build.py`, then `node test_matcher.js`.
3. Commit and push. Pages republishes `docs/` by itself. The offline cache version changes automatically, so phones pick up the new rules the next time they open the app with a signal.

## Put it in the Play Store and App Store

Not built here, because it needs Android Studio and Xcode plus developer accounts. The usual route is Capacitor, which wraps `docs/` in a native shell:

```
npm init -y
npm i @capacitor/core @capacitor/cli @capacitor/android @capacitor/ios
npx cap init "Can I pack it" za.co.example.canipackit --web-dir=docs
npx cap add android
npx cap add ios
npx cap sync
npx cap open android    # build and sign in Android Studio
npx cap open ios        # build and sign in Xcode (needs a Mac)
```

Replace `za.co.example.canipackit` with an identifier you own. Apple may reject apps that only wrap a website, so add something native or keep the installable web app.

## Before you publish

- Keep the "not an official list" wording and the source links.
- Rules change. Set a review date and re-check SAA, SACAA and IATA. The IATA DGR 68th edition starts on 1 January 2027.
- Add the other airlines (FlySafair, Airlink, Lift, CemAir) before presenting it as a general South African list. The current rules are mostly SAA's.

## Ads (Google AdSense)

Ads are built in but switched off. To turn them on, fill in `ads_config.json`:

```json
{"client": "pub-XXXXXXXXXXXXXXXX", "slot_bottom": "1234567890", "slot_feed": "0987654321"}
```

Then run `python3 build.py` and push. This adds the ad script, an `ads.txt` file and the ad wording in the privacy policy.
Layout: one ad at the bottom of the page and one after every 4th result (at most 3), each labelled "Advertisement". Nothing shows offline or when a search has fewer than 4 results.


## Word matrix and search

`build.py` builds a word matrix of about 18,000 search terms (brands, models, products and everyday names) that all point to one of the
76 rules. The generated terms live in `termgen_electronics.py`, `termgen_food.py` and `termgen_misc.py`. A term only helps people find the
type of item. The rule shown is always the rule for that type, never a rule for the specific model. Hand-written items win when a term
appears in more than one place.

When a search matches nothing, `PackMatcher.closest()` tries weak word matches, then similar spelling, then keywords such as battery, spray,
liquid or sharp. If there is still nothing, the page shows a short checklist and tells the person to ask their airline.

Run `python3 build.py` and then `node test_matcher.js`.
