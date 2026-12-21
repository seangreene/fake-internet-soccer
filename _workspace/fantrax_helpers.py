"""Shared Fantrax helpers for the season notebooks.

All Fantrax requests live here. Fantrax isn't an official API: the requests pose
as its website, so if they start failing, FANTRAX_VERSION is the first thing to bump
(find the current value in your browser's network tab: any fxpa/req request, "v").
"""
import os
from functools import lru_cache

import pandas as pd
import requests

# Override without editing: FANTRAX_VERSION=186.0.0 make update
FANTRAX_VERSION = os.environ.get('FANTRAX_VERSION', '').strip() or '189.1.16'
FANTRAX_URL = 'https://www.fantrax.com/fxpa/req'
USER_AGENT = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
MAX_GW = 38

_sessions = {}


def _session(league_id):
    """One session per league, opened by visiting the league page for cookies."""
    if league_id not in _sessions:
        s = requests.Session()
        s.headers['user-agent'] = USER_AGENT
        s.get(f'https://www.fantrax.com/fantasy/league/{league_id}/standings', timeout=30)
        _sessions[league_id] = s
    return _sessions[league_id]


def _request(league_id, method, data, ref):
    """POST one Fantrax API call (the same kind the website makes) and return its data."""
    payload = {
        'msgs': [{'method': method, 'data': {'leagueId': league_id, **data}}],
        'uiv': 3, 'refUrl': ref, 'dt': 1, 'at': 0, 'av': '0.0',
        'tz': 'America/Los_Angeles', 'v': FANTRAX_VERSION,
    }
    headers = {
        'accept': 'application/json',
        'content-type': 'text/plain',
        'origin': 'https://www.fantrax.com',
        'referer': ref,
    }
    r = _session(league_id).post(f'{FANTRAX_URL}?leagueId={league_id}', headers=headers, json=payload, timeout=30)
    if r.status_code >= 400:
        raise RuntimeError(f'Fantrax said {r.status_code} for {method} {data}: {r.text[:500]}')
    if '"STALE_CLIENT"' in r.text:
        raise RuntimeError(
            f'Fantrax rejected FANTRAX_VERSION={FANTRAX_VERSION!r} as out of date. Get the current '
            'one from your browser: open the league standings page on fantrax.com, DevTools > Network, '
            'click a "req?leagueId=..." request > Payload, copy "v". Then update FANTRAX_VERSION at the '
            'top of _workspace/fantrax_helpers.py.'
        )
    try:
        return r.json()['responses'][0]['data']
    except (ValueError, KeyError, IndexError, TypeError):
        # Fantrax answers 200 with an error object when it rejects a request,
        # e.g. when FANTRAX_VERSION is out of date or it wants a login.
        raise RuntimeError(
            f'Fantrax returned no data for {method} {data} (FANTRAX_VERSION={FANTRAX_VERSION!r}). '
            f'Its response: {r.text[:500]}'
        ) from None


@lru_cache(maxsize=None)
def get_standings(league_id, period):
    """Raw getStandings response data for one gameweek.

    The response holds both the cumulative standings ("Standings" table) and that
    gameweek's matchups ("Gameweek N" table). Cached, so detecting the latest
    gameweek and then fetching the data doesn't request anything twice.
    """
    ref = (f'https://www.fantrax.com/fantasy/league/{league_id}/standings;'
           f'view=REGULAR_SEASON;timeframeType=BY_PERIOD;timeStartType=FROM_SEASON_START;period={period}')
    return _request(league_id, 'getStandings', {
        'view': 'REGULAR_SEASON',
        'timeframeType': 'BY_PERIOD',
        'timeStartType': 'FROM_SEASON_START',
        'period': str(period),
    }, ref)


def get_player_stats(league_id, period, season, page=1, per_page=500, method='getPlayerStats'):
    """Raw player stats for one gameweek, as the league's Players page loads them.

    `season` is the seasons.json entry, which holds the Players page settings:
    players_season_code (seasonOrProjection), season_start and season_end.
    The gameweek goes in transactionPeriod; Fantrax ignores a plain "period" here.
    """
    code, start, end = season['players_season_code'], season['season_start'], season['season_end']
    ref = (f'https://www.fantrax.com/fantasy/league/{league_id}/players;'
           f'seasonOrProjection={code};timeframeTypeCode=BY_PERIOD;startDate={start};endDate={end};'
           f'transactionPeriod={period};scoringCategoryType=5?statusOrTeamFilter=ALL')
    return _request(league_id, method, {
        'seasonOrProjection': code,
        'timeframeTypeCode': 'BY_PERIOD',
        'startDate': start,
        'endDate': end,
        'transactionPeriod': str(period),
        'scoringCategoryType': '5',  # the stats view (G, A, Min ...) as on the Players page
        'statusOrTeamFilter': 'ALL',
        'pageNumber': str(page),
        'maxResultsPerPage': str(per_page),
    }, ref)


def fetch_player_stats(league_id, period, season):
    """Every player's stats for one gameweek, all pages. Returns a DataFrame."""
    rows, page, pages = [], 1, 1
    while page <= pages:
        data = get_player_stats(league_id, period, season, page)
        if 'statsTable' not in data:
            raise RuntimeError(
                'getPlayerStats answered, but not in the shape this code expects. '
                f'Top-level keys: {sorted(data)}. Paste this message to fix the parser.'
            )
        header = [c.get('shortName') or c.get('name') for c in data.get('tableHeader', {}).get('cells', [])]
        for row in data['statsTable']:
            scorer = row.get('scorer', {})
            rec = {
                'gw': period,
                'player_id': scorer.get('scorerId'),
                'player': scorer.get('name'),
                'team': scorer.get('teamShortName'),
                'pos': scorer.get('posShortNames'),
            }
            for name, cell in zip(header, row.get('cells', [])):
                rec[name] = cell.get('content')
            rows.append(rec)
        pages = int(data.get('paginatedResultSet', {}).get('totalNumPages', 1) or 1)
        page += 1
    return pd.DataFrame(rows)


def to_number(values):
    """Fantrax formats numbers for display, so 1000+ arrives as "1,012.5". Strip the commas."""
    return pd.to_numeric(pd.Series(values).astype(str).str.replace(',', '', regex=False), errors='coerce')


def _table(data, caption):
    return next((t for t in data.get('tableList', []) if t.get('caption') == caption), None)


def current_team_names(league_id, latest_gw):
    """teamId -> (name, shortName) as of latest_gw.

    Managers can rename their teams mid-season. Everything below names each team by
    its name as of the latest gameweek, matched on its Fantrax teamId, so a renamed team
    stays one team (one line, one color) across the whole season, whatever name Fantrax
    shows for earlier gameweeks. get_standings is cached, so this costs no extra request.
    """
    info = get_standings(league_id, latest_gw).get('fantasyTeamInfo', {})
    return {tid: (ti.get('name'), ti.get('shortName')) for tid, ti in info.items()}


def fetch_standings(league_id, latest_gw):
    """Standings after each gameweek, 1..latest_gw. Returns (DataFrame, team_info)."""
    records, team_info = [], {}
    current = current_team_names(league_id, latest_gw)
    for period in range(1, latest_gw + 1):
        data = get_standings(league_id, period)
        team_info = data.get('fantasyTeamInfo', {})
        tbl = _table(data, 'Standings')
        if not tbl:
            print(f'Period {period}: Standings table not found')
            continue
        for row in tbl.get('rows', []):
            fixed = row.get('fixedCells', [])
            cells = row.get('cells', [])
            cell = lambda i: cells[i].get('content') if len(cells) > i else None
            team_cell = fixed[1] if len(fixed) > 1 else {}
            team_id = team_cell.get('teamId')
            ti = team_info.get(team_id, {})
            # current name for this teamId (see current_team_names), else what the table says
            name, short = current.get(team_id, (team_cell.get('content'), ti.get('shortName')))
            records.append({
                'gw': period,
                'rank': fixed[0].get('content') if fixed else None,
                'teamId': team_id,
                'team': name,
                'shortName': short,
                'logo': ti.get('logoUrl512'),
                # header order for cells: W, D, L, Points, Win%, WW, FPtsF, FPtsA, Streak
                'W': cell(0), 'D': cell(1), 'L': cell(2), 'Points': cell(3), 'Win%': cell(4),
                'WW': cell(5), 'FPtsF': cell(6), 'FPtsA': cell(7), 'Streak': cell(8),
            })
    df = pd.DataFrame(records)
    for col in ['rank', 'W', 'D', 'L', 'Points', 'Win%', 'WW', 'FPtsF', 'FPtsA']:
        df[col] = to_number(df[col])
    return df, team_info


def fetch_matchups(league_id, latest_gw):
    """Every head-to-head matchup, gameweeks 1..latest_gw. Returns (DataFrame, team_info)."""
    records, team_info = [], {}
    current = current_team_names(league_id, latest_gw)
    for period in range(1, latest_gw + 1):
        data = get_standings(league_id, period)
        team_info = data.get('fantasyTeamInfo', {})
        # this gameweek's team names -> current names, matched on teamId (see current_team_names)
        to_current = {ti.get('name'): current[tid][0] for tid, ti in team_info.items() if tid in current}
        tbl = _table(data, f'Gameweek {period}')
        if not tbl:
            print(f'Period {period}: Head-to-head table not found')
            continue
        for row in tbl['rows']:
            c = row['cells']
            records.append({
                'gw': period,
                'away_team': to_current.get(c[0]['content'], c[0]['content']),
                'home_team': to_current.get(c[2]['content'], c[2]['content']),
                'away_score': float(str(c[1]['content']).replace(',', '')),
                'home_score': float(str(c[3]['content']).replace(',', '')),
            })
    return pd.DataFrame(records), team_info


def games_played(data):
    """Total W + D + L across all teams in a standings response, or None if no table."""
    tbl = next((t for t in data.get('tableList', []) if t.get('caption') == 'Standings'), None)
    if not tbl:
        return None
    total = 0
    for row in tbl.get('rows', []):
        for cell in row.get('cells', [])[:3]:  # W, D, L
            try:
                total += int(float(cell.get('content') or 0))
            except ValueError:
                pass
    return total


def latest_completed_gw(league_id):
    """Last gameweek whose results Fantrax has counted in the standings.

    A gameweek counts as complete when the league's total games played went up
    compared with the gameweek before it. Gameweeks that haven't been scored
    yet (or are still in progress) don't move that total.
    """
    latest, prev = 0, 0
    for period in range(1, MAX_GW + 1):
        try:
            gp = games_played(get_standings(league_id, period))
        except (requests.RequestException, RuntimeError):
            if period == 1:
                raise  # Fantrax isn't answering at all; show why instead of "no gameweeks"
            gp = None
        if gp is None:
            if period == 1:
                raise RuntimeError('Fantrax answered, but period 1 has no "Standings" table.')
            break
        if gp > prev:
            latest = period
        prev = max(prev, gp)
    return latest


def resolve_latest_gw(league_id):
    """LATEST_GW from the environment if set, otherwise auto-detect."""
    override = os.environ.get('LATEST_GW', '').strip()
    gw = int(override) if override else latest_completed_gw(league_id)
    if gw < 1:
        raise RuntimeError('No completed gameweeks found in Fantrax yet.')
    print(f'latest_gw = {gw}' + (' (from LATEST_GW)' if override else ' (auto-detected)'))
    return gw


def get_team_roster(league_id, team_id, period):
    """Raw roster for one fantasy team as it stood in one gameweek (Team Roster page)."""
    ref = f'https://www.fantrax.com/fantasy/league/{league_id}/team/roster;teamId={team_id};period={period}'
    return _request(league_id, 'getTeamRosterInfo', {'teamId': team_id, 'period': str(period)}, ref)


def _scorer_rows(obj):
    """Every dict in a Fantrax response that describes a player row (has a 'scorer')."""
    if isinstance(obj, dict):
        if isinstance(obj.get('scorer'), dict) and obj['scorer'].get('scorerId'):
            yield obj
        else:
            for v in obj.values():
                yield from _scorer_rows(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _scorer_rows(v)


ROSTER_STATUS = {'1': 'Active', '2': 'Reserve', '3': 'Injured reserve', '9': 'Minors'}


def fetch_rosters(league_id, period, names_as_of=None):
    """Who was on each fantasy team in one gameweek. One row per rostered player.

    names_as_of: a gameweek (usually the latest) whose team names to use for every
    gameweek, so a renamed team keeps one name (see current_team_names). Leave it out
    to use the names Fantrax shows for `period`.
    """
    teams = get_standings(league_id, period).get('fantasyTeamInfo', {})
    current = current_team_names(league_id, names_as_of) if names_as_of else {}
    rows = []
    for team_id, info in teams.items():
        data = get_team_roster(league_id, team_id, period)
        for row in _scorer_rows(data):
            status = str(row.get('statusId', ''))
            rows.append({
                'gw': period,
                'player_id': row['scorer']['scorerId'],
                'fantasy_team': current.get(team_id, (info.get('name'),))[0],
                'fantasy_team_short': current.get(team_id, (None, info.get('shortName')))[1],
                'roster_status': ROSTER_STATUS.get(status, status or None),
            })
    if teams and not rows:
        raise RuntimeError(
            'getTeamRosterInfo answered, but no player rows were found in it. '
            f'Top-level keys: {sorted(data)}. Paste this message to fix the parser.'
        )
    return pd.DataFrame(rows).drop_duplicates(['gw', 'player_id'])
