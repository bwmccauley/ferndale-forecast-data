# Ferndale Forecast data

The readings and settings behind [Ferndale Forecast](https://bwmccauley.github.io/ferndale-forecast/) (code: [ferndale-forecast](https://github.com/bwmccauley/ferndale-forecast)).

This repo holds **data only**. It is separate from the site's code on purpose: the access token used to enter readings can change files here but cannot touch the site's code.

- `data.json` settings (`cfg`) and every reading (`readings`). One object per reading. Required: `ts` (milliseconds since 1970) and `t` (temperature, °F). Optional: `h` humidity %, `p` pressure inHg, `w` wind mph, `g` gust mph, `r` rain in, `sky` (`sunny`, `partly`, `cloudy`, `rain`, `snow`: the console's forecast picture), and `sources`.
- Top of the file: `"schema": 2`. In schema 2 a reading may have `sources`, an object that lists only the values that did **not** come from the console, for example `"sources": {"w": "apple", "g": "apple"}`. No `sources` means every value is from the console. Known names: `apple` (Apple Weather for Ferndale), later `nws:<station>`. The old `src` flag (schema 1) is still read by the site but is not allowed in schema 2.
- Units are fixed: °F, mph, inHg, inches.
- `tools/check_data.py` checks `data.json`. It runs on every push (`.github/workflows/validate-data.yml`). Run `python3 tools/check_data.py` before committing by hand.

## Rules

- Never delete a reading to fix a mistake without a reason. History is kept by Git, but the site shows only what is in `data.json`.
- Keep station coordinates to 2 decimals (about 1 km). Never add a street address or indoor readings.
- To restore an older version: `git log -- data.json`, then `git checkout <commit> -- data.json` and commit.

## Entering readings

Owner only, through the site's **Station owner** box. Use a fine-grained token limited to this repository with **Contents: Read and write** and an expiry date.

## Corrections and deletions

- A reading corrected from the site's Station owner box gets `"corrected": <milliseconds since 1970>` and its new values. The earlier values stay in this repository's Git history. The time of a reading is never edited.
- A reading is deleted only here in Git, never from the site. Put the reason in the commit message. Old readings are kept by default.
