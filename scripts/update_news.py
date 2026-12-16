"""Replace the block between the NEWS markers in README.md with the latest PURIST News items from the public RSS feed."""
import re, urllib.request, email.utils, html

FEED = "https://www.purist.online/rss.xml"
N = 5

xml = urllib.request.urlopen(urllib.request.Request(FEED, headers={"User-Agent": "becreative-profile-bot"}), timeout=30).read().decode("utf-8")
lines = []
for item in re.findall(r"<item>(.*?)</item>", xml, re.S):
    link = re.search(r"<link>(.*?)</link>", item).group(1).strip()
    if "/pages/news/" not in link:
        continue
    title = html.unescape(re.sub(r"^<!\[CDATA\[|\]\]>$", "", re.search(r"<title>(.*?)</title>", item, re.S).group(1).strip()))
    pub = re.search(r"<pubDate>(.*?)</pubDate>", item)
    day = email.utils.parsedate_to_datetime(pub.group(1)).strftime("%b %d") if pub else ""
    lines.append(f"- `{day}` [{title}]({link})")
    if len(lines) == N:
        break

if lines:
    readme = open("README.md", encoding="utf-8").read()
    block = "<!-- NEWS:START -->\n" + "\n".join(lines) + "\n<!-- NEWS:END -->"
    new = re.sub(r"<!-- NEWS:START -->.*?<!-- NEWS:END -->", block, readme, flags=re.S)
    open("README.md", "w", encoding="utf-8").write(new)
