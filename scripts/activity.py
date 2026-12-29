"""Build a weekly activity card from GitHub's public profile data."""
import json
import subprocess
from html import escape
from pathlib import Path

QUERY = """query {
  user(login:"Carmunra") {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
    repositories(first:100, privacy:PUBLIC, isFork:false, ownerAffiliations:OWNER) {
      nodes { primaryLanguage { name } }
    }
  }
}"""


def render(user):
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"][-26:]
    days = [d for w in weeks for d in w["contributionDays"]]
    counts = [day["contributionCount"] for day in days]
    languages = {}
    for repo in user["repositories"]["nodes"]:
        if repo["primaryLanguage"]:
            name = repo["primaryLanguage"]["name"]
            languages[name] = languages.get(name, 0) + 1
    top = sorted(languages, key=lambda k: (-languages[k], k))[:3]
    run = best = 0
    for count in counts:
        run = run + 1 if count else 0
        best = max(best, run)
    blocks = []
    for i, week in enumerate(weeks):
        for j, day in enumerate(week["contributionDays"]):
            n = day["contributionCount"]
            color = ["#292849", "#40588a", "#347d96", "#49d6be", "#bdff67"][sum(n >= k for k in (1, 3, 6, 10))]
            blocks.append(f'<rect x="{32+i*18}" y="{61+j*18}" width="15" height="15" rx="3" fill="{color}"/>')
    labels = escape(" · ".join(f"{name} ({languages[name]})" for name in top))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="240" viewBox="0 0 1000 240">
<rect width="1000" height="240" rx="18" fill="#100f2b"/>
<g font-family="monospace" fill="#eef1ff" font-size="19">
<text x="32" y="37" fill="#baff65">ATIVIDADE / 26 SEMANAS</text>
{''.join(blocks)}
<text x="32" y="218">{days[0]['date']} — {days[-1]['date']}</text>
<text x="535" y="74" font-size="25">{sum(counts)} contribuições</text>
<text x="535" y="112">Maior sequência · {best} dias</text>
<text x="535" y="158" fill="#63edd8">Linguagens por repositório</text>
<text x="535" y="191" font-size="16">{labels}</text>
</g></svg>"""


if __name__ == "__main__":
    payload = json.loads(subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + QUERY]))
    Path("assets/activity.svg").write_text(render(payload["data"]["user"]), encoding="utf-8")
