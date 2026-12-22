# Fake Internet Soccer

The website for the Fake Internet Soccer fantasy league, built with the LA Times' [Baker](https://github.com/datadesk/baker):

- **Home** (`index.html`): for each season, a bump chart of the standings race, a head-to-head grid and the season's biggest thumpings, plus a current-form table; all charted in Datawrapper.
- **Park the bus** (`bus.html`): each team's points by player position, as sortable radial charts built in Svelte and Layer Cake.

## How it works

1. **Data:** notebooks in `_workspace/` pull each gameweek from Fantrax's (unofficial) API.
2. **Charts:** the Datawrapper notebooks upload their data and republish the charts. The bus page's data is a JSON file the site reads directly.
3. **Site:** Baker builds the pages. Before every build, `_workspace/datawrapper-versions.mjs` looks up each chart's newest published version so the page never shows a stale one.
4. **Hosting:** the built `_dist` folder is uploaded to S3.

On GitHub, steps 1–4 run on their own: **Update charts** runs `make update`, `make players`, `make bench` and `make owngoals` every day at 4:20 p.m. Pacific (5:20 p.m. during daylight time), commits everything they wrote and then starts **Deploy to production**.

## The data process

Every notebook works out the season (`SEASON`, default the newest in `_workspace/seasons.json`) and the latest finished gameweek (`LATEST_GW`, default: the last gameweek Fantrax has counted in the standings).

| Notebook | Run by | From Fantrax | Writes |
|---|---|---|---|
| `standings.ipynb` | `make update` | standings after every gameweek | `data/output/standings/`, `data/output/datawrapper/` CSVs; bump chart; version in `_data/charts.json` |
| `scores.ipynb` | `make update` | every head-to-head matchup | `data/output/h2h/` and `data/output/scores/` CSVs; head-to-head grid, form table and thumpings charts; versions in `_data/charts.json` and `_data/form.json` (plus the form table's gameweek range) |
| `player-stats.ipynb` | `make players` | every player's stats per gameweek, and each fantasy team's roster per gameweek | `data/output/players/player-stats-season-N.csv`; `_data/points_by_position.json` for the bus page |
| `bench-warmers.ipynb` | `make bench` | nothing (reads the player-stats CSV, so run `make players` first) | `data/output/bench/` CSVs; `_data/bench_warmers.json` for the bench-warmers page |
| `owngoals.ipynb` | `make owngoals` | nothing (reads the player-stats CSV, so run `make players` first) | `data/output/owngoals/owngoals-season-N.csv`; `_data/owngoals.json` for the own-goals page |

(CSV paths are under `_workspace/`.)

A few things worth knowing:

- **Who owned a player when.** The Players page's `Sta` column is a player's *current* status, so `player-stats.ipynb` downloads every team's roster for every gameweek and joins on player and gameweek. `roster_status` says whether he was in the lineup (`Active`) or on the bench (`Reserve`, `Injured reserve`).
- **Only lineup points count.** The bus page sums `Active` players only. That's checked against the standings: each team's lineup points equal its head-to-head score every gameweek, and its season total equals `FPtsF`.
- **Numbers over 1,000.** Fantrax sends display text like `"1,012.5"`; `to_number()` in `fantrax_helpers.py` strips the commas. Without it those values silently become blanks.
- **Requests are cached within a run**, so detecting the latest gameweek and downloading it don't ask Fantrax twice.

## Setup

```sh
npm install
make install          # Python packages for the notebooks
```

Put a Datawrapper API token (scopes: chart:read, chart:write) in a `.env` file at the repo root. It's git-ignored.

```
DATAWRAPPER_API_TOKEN=your-token
```

`.env` takes priority over a token exported in your shell. If your notebooks run in a different Python, pass it along: `make update PYTHON=/path/to/python`.

## Everyday commands

| Command | What it does |
|---|---|
| `npm start` | Local preview with live reload |
| `make update` | Run both notebooks for the newest season |
| `make update LATEST_GW=10` | Force the gameweek instead of auto-detecting it |
| `make update SEASON=15` | Run a specific season |
| `make standings` / `make scores` | Run one notebook |
| `make players` | Player stats by gameweek + the bus page's data |
| `make bench` | The bench-warmers page's data (after `make players`) |
| `make owngoals` | Dropped players and their next week's points (after `make players`) |
| `make recolor` | Re-apply `team-colors.json` to every season's bump chart and republish |

The executed notebooks land in `_workspace/runs/`. Open one to see which cell failed.

## Starting a new season

1. Add the season to `_workspace/seasons.json`. Everything comes from the new league on fantrax.com:
   ```json
   "17": {
     "league_id": "...",
     "players_season_code": "SEASON_..._BY_PERIOD",
     "season_start": "2027-08-20",
     "season_end": "2028-05-28"
   }
   ```
   - `league_id`: the code in the league's URL (`/fantasy/league/<league_id>/...`).
   - `players_season_code`, `season_start`, `season_end`: open the league's **Players** page with the time frame set to gameweeks. They're the `seasonOrProjection`, `startDate` and `endDate` values in that page's URL. (Only `make players` and the bus page need these.)
2. Add any new or renamed teams to `_workspace/data/team-colors.json`.
3. Update the headline in `_data/meta.aml`.
4. Run `make update`, then `make players`. The first `make update` copies last season's Datawrapper charts, strips "(Copy)" from their titles and records the new chart IDs in `_data/charts.json`. The form table is reused, not copied.
5. If Fantrax rejects the requests ("App Update Required"), bump `FANTRAX_VERSION` in `_workspace/fantrax_helpers.py` (see Troubleshooting).

## Team colors

`_workspace/data/team-colors.json` maps every team name from every season to a color, in the same `{"Team name": "#hex"}` shape Datawrapper uses. A team that's missing (or set to `"TK"`) still gets a temporary unused color and a printed warning, so a mid-season rename never breaks a run. Names have to match Fantrax exactly.

## The form table

One Datawrapper table (`JePAw`, set in `_data/form.json`) is overwritten on each run of the newest season, never copied per season. Its columns are always `-4 … Latest` so the cell colors stay attached. Results are ✓ / ✗ / – (en dash), and the colors live in `FORM_BACKGROUND` and `FORM_TEXT` in `scores.ipynb`. The site hides the form table when an older season is selected.

## Deploying

Go to the repo's **Actions** tab, then **Deploy to production**, then **Run workflow**. Publishing a release works too. It needs these repository secrets:

- `BAKER_AWS_ACCESS_KEY_ID`, `BAKER_AWS_SECRET_ACCESS_KEY`
- `BAKER_AWS_S3_PRODUCTION_REGION`, `BAKER_AWS_S3_PRODUCTION_BUCKET`
- `DATAWRAPPER_API_TOKEN` (also used by **Update charts**)

The site is uploaded to the bucket root because `slug` in `meta.aml` is empty.

## Files

| Path | What's in it |
|---|---|
| `_data/charts.json` | Datawrapper chart IDs and versions per season: `standings` (bump chart), `h2h`, `thumpings` |
| `_data/form.json` | The form table's chart ID, version and gameweek range |
| `_data/points_by_position.json` | Bus page data: `latest_gw` and each team's lineup points by position |
| `_workspace/seasons.json` | Fantrax league ID per season |
| `_workspace/dw_helpers.py` | Datawrapper: token, chart copying, publishing |
| `_workspace/fantrax_helpers.py` | All Fantrax requests, latest-gameweek detection |
| `_workspace/recolor_charts.py` | `make recolor` |
| `_workspace/archive/` | Old per-season notebooks (S12–S16) and the old color CSV, for reference only |

## Troubleshooting

- **401/403 from Datawrapper:** the token in `.env` is wrong, deleted or missing a scope.
- **Fantrax step fails or returns nothing:** Fantrax isn't an official API. All its requests live in `_workspace/fantrax_helpers.py` and pose as its website; try bumping `FANTRAX_VERSION` there first. To find the current value: on fantrax.com, open DevTools → Network, click any `req?leagueId=…` request → Payload, and copy `"v"`. Fantrax could also be blocking GitHub's servers, in which case run `make update` locally.
- **Wrong gameweek:** auto-detection counts a gameweek once Fantrax adds it to the standings. Override with `LATEST_GW`.
