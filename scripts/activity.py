"""Render the last 26 complete Sunday-Saturday weeks from the public calendar."""
from datetime import date, timedelta
from pathlib import Path
import json
import os
import re
from urllib.request import urlopen

owner = os.environ.get("GITHUB_REPOSITORY_OWNER")
if not owner:
    # The numeric account ID remains stable across username changes.
    with urlopen("https://api.github.com/user/244486120", timeout=25) as response:
        owner = json.load(response)["login"]
with urlopen(f"https://github.com/users/{owner}/contributions", timeout=25) as response:
    page = response.read().decode()
days = dict(re.findall(r'data-date="([0-9-]+)" id="([^"]+)"', page))
counts = dict(re.findall(r'<tool-tip [^>]*for="([^"]+)"[^>]*>(No|[0-9,]+) contributions? on', page))
end = date.fromisoformat(max(days))
end -= timedelta(days=(end.weekday()-5) % 7)
start = end - timedelta(days=181)
values = []
for i in range(182):
    raw = counts[days[(start + timedelta(days=i)).isoformat()]]
    values.append(0 if raw == "No" else int(raw.replace(",", "")))
weeks = [sum(values[i:i+7]) for i in range(0, 182, 7)]
peak = max(weeks) or 1
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 152">',
       '<style>text{font:20px Arial,sans-serif;fill:#596675}@media(prefers-color-scheme:dark){text{fill:#adbac7}}</style>']
for i, n in enumerate(weeks):
    h = max(3, round(n / peak * 86))
    svg.append(f'<rect x="{4+i*37}" y="{98-h}" width="26" height="{h}" rx="3" fill="#3884ef" opacity="{0.3+0.7*n/peak:.2f}"><title>{n} contributions</title></rect>')
svg.append(f'<text x="4" y="136">{start:%d %b %Y}</text><text x="480" y="136" text-anchor="middle">{sum(weeks):,} contributions in 26 weeks</text><text x="955" y="136" text-anchor="end">{end:%d %b %Y}</text></svg>')
Path("assets/activity.svg").write_text("\n".join(svg), encoding="utf-8")
print(svg[-1])
