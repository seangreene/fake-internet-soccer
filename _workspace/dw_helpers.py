"""Shared Datawrapper helpers for the season notebooks."""
import json
import os
import re
from pathlib import Path

import requests

BASE_URL = 'https://api.datawrapper.de/v3/charts'
CHARTS_JSON = Path(__file__).resolve().parent.parent / '_data' / 'charts.json'


ENV_FILE = Path(__file__).resolve().parent.parent / '.env'


def get_token():
    """Token from the repo's .env file if there is one, otherwise the environment.

    .env wins so a stale `export` in your shell can't quietly override it;
    GitHub Actions has no .env and uses the repository secret.
    """
    token = None
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            key, _, value = line.partition('=')
            if key.replace('export ', '').strip() == 'DATAWRAPPER_API_TOKEN':
                token = value.strip().strip('"').strip("'")
    token = token or os.environ.get('DATAWRAPPER_API_TOKEN')
    if not token:
        raise RuntimeError(
            f'No Datawrapper token found. Add this line to {ENV_FILE}:\n'
            '  DATAWRAPPER_API_TOKEN=your-token'
        )
    return token


def check(r):
    """raise_for_status, with a hint for the usual Datawrapper auth problems."""
    if r.status_code in (401, 403):
        raise RuntimeError(
            f'Datawrapper said {r.status_code} for {r.url}. The token in {ENV_FILE} '
            '(or DATAWRAPPER_API_TOKEN) was rejected: it may be an old or deleted key, '
            'or it may be missing the chart:read / chart:write scopes.'
        )
    if r.status_code >= 400:
        raise RuntimeError(f'Datawrapper said {r.status_code} for {r.request.method} {r.url}: {r.text[:500]}')
    return r


def headers(content_type='application/json'):
    return {
        'accept': '*/*',
        'Authorization': f'Bearer {get_token()}',
        'content-type': content_type,
    }


def load_charts():
    with CHARTS_JSON.open(encoding='utf-8') as f:
        return json.load(f)


def save_charts(charts):
    with CHARTS_JSON.open('w', encoding='utf-8') as f:
        json.dump(charts, f, indent=2)


def fix_title(chart_id, season, template_season):
    """Drop Datawrapper's "(Copy)" suffix and swap the old season number for the new one."""
    r = requests.get(f'{BASE_URL}/{chart_id}', headers=headers())
    check(r)
    old_title = r.json().get('title') or ''
    new_title = re.sub(r'\s*\(Copy\)\s*$', '', old_title)
    new_title = new_title.replace(f'Season {template_season}', f'Season {season}')
    if new_title != old_title:
        p = requests.patch(f'{BASE_URL}/{chart_id}', json={'title': new_title}, headers=headers())
        check(p)
        print(f'Retitled {chart_id}: {old_title!r} -> {new_title!r}')


# Charts each season has its own copy of (keys in _data/charts.json)
CHART_KINDS = ('standings', 'h2h', 'thumpings')


def ensure_season_charts(season, template_season):
    """Make sure `season` has every per-season chart (CHART_KINDS) in charts.json.

    Missing charts are created by copying the template season's chart in
    Datawrapper, or, if the template season doesn't have that kind (e.g. when
    backfilling thumpings for old seasons), the newest season that does.
    A kind set to null in charts.json is switched off for that season and skipped.
    """
    season, template_season = str(season), str(template_season)
    charts = load_charts()
    entry = charts.get(season, {})

    for kind in CHART_KINDS:
        if kind in entry and entry[kind] is None:
            continue  # switched off for this season ("thumpings": null in charts.json)
        if entry.get(kind, {}).get('chart_id'):
            # already exists; still tidy the title in case an earlier run left "(Copy)"
            fix_title(entry[kind]['chart_id'], season, template_season)
            continue
        src_season = template_season if charts.get(template_season, {}).get(kind) else max(
            (s for s in charts if charts[s].get(kind)), key=int
        )
        src_id = charts[src_season][kind]['chart_id']
        r = requests.post(f'{BASE_URL}/{src_id}/copy', headers=headers())
        check(r)
        new_id = r.json()['id']
        print(f'Created Season {season} {kind} chart {new_id} (copy of {src_id})')
        entry[kind] = {'chart_id': new_id, 'version': 0}
        charts[season] = entry
        save_charts(charts)  # save right away so a later error can't cause duplicate copies
        fix_title(new_id, season, src_season)

    charts[season] = entry
    save_charts(charts)
    return entry


def publish(chart_id, season=None, kind=None):
    """Hide the chart's Datawrapper title, publish it and return its new public version.

    With season and kind, also records the version in charts.json.
    """
    # Our HTML shows the chart titles (index.html), so hide Datawrapper's own.
    # Done here so every chart the notebooks publish, including a new season's
    # copies, comes out the same way. The footer (source, download links) stays.
    check(requests.patch(
        f'{BASE_URL}/{chart_id}',
        json={'metadata': {'describe': {'hide-title': True}}},
        headers=headers(),
    ))
    r = requests.post(f'{BASE_URL}/{chart_id}/publish', headers=headers())
    check(r)
    version = r.json()['data']['publicVersion']
    if season is not None and kind is not None:
        charts = load_charts()
        charts[str(season)][kind]['version'] = version
        save_charts(charts)
    print(f'Published {kind or "chart"} {chart_id} v{version}')
    return version
