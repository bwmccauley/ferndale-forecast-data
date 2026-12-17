# Ferndale Forecast data

The readings and settings behind [Ferndale Forecast](https://bwmccauley.github.io/ferndale-forecast/) (code: [ferndale-forecast](https://github.com/bwmccauley/ferndale-forecast)).

This repo holds **data only**. It is separate from the site's code on purpose: the access token used to enter readings can change files here but cannot touch the site's code.

- `data.json` settings (`cfg`) and every reading (`readings`). One object per reading. Required: `ts` (milliseconds since 1970) and `t` (temperature, °F). Optional: `h` humidity %, `p` pressure inHg, `w` wind mph, `g` gust mph, `r` rain in, `sky` (`sunny`, `partly`, `cloudy`, `rain`, `snow`), `src` (wind, gust and rain came from another source, not the station).
- `tools/check_data.py` checks `data.json`. It runs on every push (`.github/workflows/validate-data.yml`). Run `python3 tools/check_data.py` before committing by hand.

## Rules

- Never delete a reading to fix a mistake without a reason. History is kept by Git, but the site shows only what is in `data.json`.
- Keep station coordinates to 2 decimals (about 1 km). Never add a street address or indoor readings.
- To restore an older version: `git log -- data.json`, then `git checkout <commit> -- data.json` and commit.

## Entering readings

Owner only, through the site's **Station owner** box. Use a fine-grained token limited to this repository with **Contents: Read and write** and an expiry date.
