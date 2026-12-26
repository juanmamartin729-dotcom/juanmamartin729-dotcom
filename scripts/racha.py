import json, os, urllib.request
from datetime import date, datetime, timedelta, timezone

USER = "juanmamartin729-dotcom"
START = date(2025, 12, 18)
TODAY = datetime.now(timezone.utc).date()
TOKEN = os.environ["GH_TOKEN"]

QUERY = """query($u: String!, $f: DateTime!, $t: DateTime!) {
  user(login: $u) { contributionsCollection(from: $f, to: $t) {
    contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }"""


def fetch(a, b):
    body = {"query": QUERY, "variables": {"u": USER,
            "f": a.isoformat() + "T00:00:00Z", "t": b.isoformat() + "T23:59:59Z"}}
    req = urllib.request.Request("https://api.github.com/graphql",
          data=json.dumps(body).encode(),
          headers={"Authorization": "bearer " + TOKEN})
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        raise SystemExit(f"Error de la API: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [(d["date"], d["contributionCount"])
            for w in cal["weeks"] for d in w["contributionDays"]]


# La API solo admite un año por consulta: partimos el rango en dos
mid = START + timedelta(days=364)
days = fetch(START, min(mid, TODAY))
if TODAY > mid:
    days += fetch(mid + timedelta(days=1), TODAY)

days = sorted(set((d, c) for d, c in days
              if START.isoformat() <= d <= TODAY.isoformat()))
counts = [c for _, c in days]
total = sum(counts)

# Racha actual: si hoy aún no tiene actividad, no cuenta como rota
i = len(counts) - 1
if counts[i] == 0:
    i -= 1
cur = 0
while i >= 0 and counts[i] > 0:
    cur += 1
    i -= 1

# Racha más larga
best = run = 0
for c in counts:
    run = run + 1 if c > 0 else 0
    best = max(best, run)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="760" height="170" viewBox="0 0 760 170">
  <defs>
    <linearGradient id="fondo" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="100%" stop-color="#161b22"/>
    </linearGradient>
    <linearGradient id="barra" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#00FF9C"/>
      <stop offset="100%" stop-color="#1572B6"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="758" height="168" rx="16" fill="url(#fondo)" stroke="#30363d"/>
  <text x="30" y="42" font-family="Fira Code, Consolas, monospace" font-size="16" fill="#00FF9C">$ git log --streak</text>
  <text x="730" y="42" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="13" fill="#8b949e">18 dic 2025 → hoy</text>

  <text x="30" y="88" font-family="Segoe UI, Arial, sans-serif" font-size="40" font-weight="700" fill="#ffffff">{total}</text>
  <text x="30" y="112" font-family="Segoe UI, Arial, sans-serif" font-size="14" fill="#8b949e">Contribuciones totales</text>
  <rect x="30" y="126" width="200" height="8" rx="4" fill="#21262d"/>
  <rect x="30" y="126" width="{int(200 * min(total / 500, 1))}" height="8" rx="4" fill="url(#barra)"/>

  <text x="280" y="88" font-family="Segoe UI, Arial, sans-serif" font-size="40" font-weight="700" fill="#ffffff">{cur}</text>
  <text x="280" y="112" font-family="Segoe UI, Arial, sans-serif" font-size="14" fill="#8b949e">Racha actual</text>
  <rect x="280" y="126" width="200" height="8" rx="4" fill="#21262d"/>
  <rect x="280" y="126" width="{int(200 * cur / best) if best else 0}" height="8" rx="4" fill="url(#barra)"/>

  <text x="530" y="88" font-family="Segoe UI, Arial, sans-serif" font-size="40" font-weight="700" fill="#ffffff">{best}</text>
  <text x="530" y="112" font-family="Segoe UI, Arial, sans-serif" font-size="14" fill="#8b949e">Racha más larga</text>
  <rect x="530" y="126" width="200" height="8" rx="4" fill="#21262d"/>
  <rect x="530" y="126" width="{int(200 * min(best / 30, 1))}" height="8" rx="4" fill="url(#barra)"/>
</svg>
"""

with open("racha.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print(f"total={total} actual={cur} mejor={best}")
