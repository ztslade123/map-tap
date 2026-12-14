# Map Tap

Zach's saved NYC spots on one map: filter by list, search, and open any place in Google Maps.

Live: https://ztslade123.github.io/map-tap/

## Updating from Google Maps

1. Export the **Saved** lists from [Google Takeout](https://takeout.google.com) and unzip it.
2. `python3 scripts/parse_takeout.py <Takeout/Saved> work/places.json`
3. `GOOGLE_MAPS_KEY=... python3 scripts/geocode.py work/places.json work/coords.json` (looks up only places not already in coords.json)
4. `python3 scripts/build.py work/places.json work/coords.json x data/places.json`, then inline it into `scripts/template.html` to produce `index.html`.

Never commit an API key.

## Data

`data/places.json` holds `{cats, places}`. Each place has name, primary category, all lists, Google Maps URL, lat/lng and address, so the same data can feed a mobile app later.
