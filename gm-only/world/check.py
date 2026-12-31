"""Check both Orvel shelves and keep the public reading path self-contained."""

from pathlib import Path
import re
from xml.etree import ElementTree


def check(root):
    players = root / "world"
    referees = root / "gm-only/world"
    pages = {}
    anchors = {}
    for shelf, names in (
        (players, "README atlas far history index people rainward roads trade wonders"),
        (referees, "README annals atlas bell-sand currents editorial first-gardens forest frontiers hesh house incomes "
                   "index islands namar north rainward uplands wilds year"),
    ):
        expected = {shelf / (name + ".md") for name in names.split()}
        assert set(shelf.rglob("*.md")) == expected, shelf
        for page in sorted(expected):
            body = page.read_text(encoding="utf-8")
            pages[page] = body
            anchors[page] = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                             for h in re.findall(r"^#+ (.+)$", body, re.M)}
            if shelf == players:
                assert not re.search(r"referee|gm.only|unattended|the chief of the outriders|"
                                     r"a dozen mares arrived|a floating horse pen|"
                                     r"seff wants to keep|by first frost", body, re.I), page
            else:
                assert re.search(r"GM |referee", body.split("\n\n", 2)[1], re.I), page

    charts = {players / "orvel.svg", players / "routes.svg",
              players / "wide.svg", players / "crossing.svg"}
    assert set(players.rglob("*.svg")) == charts
    for chart in charts:
        tree = ElementTree.parse(chart)
        ids = {node.get("id") for node in tree.iter()}
        for node in tree.iter():
            for attr, value in node.items():
                if attr.endswith("href"):
                    assert value.startswith("#") and value[1:] in ids, chart

    links = 0
    for page, body in pages.items():
        for link in re.findall(r"\]\(([^)]+)\)", body):
            if page == referees / "editorial.md" and link in {
                "https://www.dndbeyond.com/resources/2037-the-forgotten-realms",
                "https://marketplace.dndbeyond.com/settings/eberron-rising-from-the-last-war",
                "https://www.dndbeyond.com/sources/dnd/paitm",
                "https://oceanservice.noaa.gov/facts/upwelling.html",
                "https://eros.usgs.gov/earthshots/oxbow-lakes",
                "https://www.metmuseum.org/art/collection/search/545194",
            }:
                continue
            path, _, anchor = link.partition("#")
            target = (page.parent / path).resolve() if path else page
            assert target in pages or target in charts, (page, link)
            if page.parent == players:
                assert target.parent == players, (page, link)
            assert not anchor or anchor in anchors[target], (page, link)
            links += 1
    print(f"Verified {len(pages)} chapters, {len(charts)} charts and {links} links.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable Python assertions")
    check(Path(__file__).resolve().parents[2])
