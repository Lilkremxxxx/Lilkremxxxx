"""Draws the account's commits and contributions of the last 12 months, for desktop and phone.

Run: GH_TOKEN=... python3 scripts/activity.py <github login> <output folder>   (needs: pip install fonttools)
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

from brand import BLUE, ACCENT, TEXT, TEXT2, panel, path, text

QUERY = '''query($login: String!) { user(login: $login) { contributionsCollection {
  totalCommitContributions restrictedContributionsCount
  contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
  commitContributionsByRepository(maxRepositories: 100) { repository { name isPrivate } contributions { totalCount } }
} } }'''


def fetch(login):
    request = urllib.request.Request(
        'https://api.github.com/graphql', json.dumps({'query': QUERY, 'variables': {'login': login}}).encode(),
        {'Authorization': f'Bearer {os.environ["GH_TOKEN"]}', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        reply = json.load(response)
    if reply.get('errors') or not reply['data']['user']:
        raise SystemExit(f'GitHub API error: {reply}')
    return reply['data']['user']['contributionsCollection']


def summarise(data):
    weeks = [w['contributionDays'] for w in data['contributionCalendar']['weeks']]
    repos = {}
    for entry in data['commitContributionsByRepository']:
        repo, count = entry['repository'], entry['contributions']['totalCount']
        if not repo['isPrivate']:  # a repo and its copy under another account share the same commits: count them once
            repos[repo['name']] = max(count, repos.get(repo['name'], 0))
    return {
        'total': data['contributionCalendar']['totalContributions'],
        'commits': data['totalCommitContributions'],
        'private': data['restrictedContributionsCount'],
        'active': sum(d['contributionCount'] > 0 for w in weeks for d in w),
        'weeks': [(w[0]['date'], sum(d['contributionCount'] for d in w)) for w in weeks],
        'repos': sorted(repos.items(), key=lambda r: -r[1])[:5],
    }


def fit(string, size, room):
    if text(string, 0, 0, size, 800)[1] <= room:
        return string
    while text(string + '…', 0, 0, size, 800)[1] > room:
        string = string[:-1]
    return string + '…'


def draw(s, now, width, pad, columns, big, small, chart, bars):
    """chart = (x, y, width, height) of the weekly bars; bars = (x, y, width) of the repository list."""
    out, order = [], 0
    figures = [(s['total'], 'total contributions', ACCENT), (s['commits'], 'public commits', TEXT),
               (s['private'], 'private contributions', TEXT), (s['active'], 'active days', TEXT)]
    for i, (value, label, color) in enumerate(figures):
        x, y = pad + i % columns * (width - 2 * pad) / columns, pad + big * .8 + i // columns * big * 2
        out += [path(f'{value:,}', x, y, big, 800, color), path(label, x, y + small * 1.6, small)]

    x, y, wide, high = chart
    out.append(path('Contributions per week', x, y, small * 1.1, 800, TEXT))
    top, base = y + small * 2.6, y + small * 2.6 + high
    step, peak = wide / len(s['weeks']), max(1, *(n for _, n in s['weeks']))
    month, marked = datetime.fromisoformat(s['weeks'][0][0]).strftime('%b'), False
    for i, (date, count) in enumerate(s['weeks']):
        left, tall = x + i * step, max(3, count / peak * high)
        out.append(f'<rect class="b" style="animation-delay:{i * .018:.2f}s" x="{left:.1f}" y="{base - tall:.1f}" width="{step * .68:.1f}" height="{tall:.1f}" '
                   f'rx="{min(step * .3, tall / 2):.1f}" fill="{"url(#c)" if count else "#fff"}"{"" if count else " fill-opacity=" + chr(34) + ".14" + chr(34)}/>')
        if count == peak and not marked:
            marked = True
            edge = left + step * .68
            out.append(path(str(count), edge, base - tall - small * .4, small, 800, ACCENT, 'end') if i > len(s['weeks']) / 2
                       else path(str(count), left, base - tall - small * .4, small, 800, ACCENT))
        name = datetime.fromisoformat(date).strftime('%b')
        if name != month:
            if order % 2 == 0 and left + small * 2 < x + wide:
                out.append(path(name, left, base + small * 1.6, small))
            month, order = name, order + 1

    x, y, wide = bars
    out.append(path('Commits by public repo', x, y, small * 1.1, 800, TEXT))
    most = max([1] + [n for _, n in s['repos']])
    for i, (name, count) in enumerate(s['repos']):
        row = y + small * 2.3 + i * small * 2.35
        room = wide - text(f'{count:,}', 0, 0, small, 800)[1] - small
        out += [path(fit(name, small, room), x, row, small, 800, TEXT2), path(f'{count:,}', x + wide, row, small, 800, TEXT, 'end'),
                f'<rect x="{x}" y="{row + small * .5:.1f}" width="{wide}" height="{small * .36:.1f}" rx="{small * .18:.1f}" fill="#fff" fill-opacity=".08"/>',
                f'<rect class="r" style="animation-delay:{.3 + i * .1:.1f}s" x="{x}" y="{row + small * .5:.1f}" width="{max(small * .36, wide * count / most):.1f}" height="{small * .36:.1f}" rx="{small * .18:.1f}" fill="{ACCENT}"/>']

    foot = max(base + small * 1.6, y + small * 2.3 + (len(s['repos']) - 1) * small * 2.35 + small) + small * 2.6
    out += [f'<circle class="p" cx="{pad + small * .3:.1f}" cy="{foot - small * .34:.1f}" r="{small * .28:.1f}" fill="{ACCENT}"/>',
            path(f'Updated {now.day} {now:%b %Y, %H:%M} (UTC+7)', pad + small, foot, small)]
    label = f'{s["total"]:,} contributions in the last 12 months. ' + ', '.join(f'{n}: {c} commits' for n, c in s['repos'])
    style = ('.b,.r{transform-box:fill-box;animation:up .9s cubic-bezier(.16,1,.3,1) both}.b{transform-origin:bottom}.r{transform-origin:left;animation-name:grow}'
             '.p{animation:beat 2.6s ease-in-out infinite}@keyframes up{from{transform:scaleY(0)}}@keyframes grow{from{transform:scaleX(0)}}@keyframes beat{50%{opacity:.35}}')
    defs = (f'<linearGradient id="c" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{top:.0f}" y2="{base:.0f}"><stop stop-color="{ACCENT}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>')
    return panel(width, round(foot + pad * .75), escape(label, quote=True), style, defs, ''.join(out))


if __name__ == '__main__':
    login, folder = sys.argv[1], Path(sys.argv[2])
    stats = summarise(fetch(login))
    print(stats)
    now = datetime.now(timezone(timedelta(hours=7)))
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'activity.svg').write_text(draw(stats, now, 1280, 56, 4, 64, 21, (56, 238, 700, 170), (836, 238, 388)))
    (folder / 'activity-mobile.svg').write_text(draw(stats, now, 720, 40, 2, 76, 29, (40, 392, 640, 210), (40, 790, 640)))
