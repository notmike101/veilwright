"""Check both Orvel shelves and keep the public reading path self-contained."""

from math import acos, cos, degrees, radians, sin
from pathlib import Path
import re
from xml.etree import ElementTree


def check_passages(chart, regional, fan):
    """An actual route may run long, but it cannot beat the great circle."""
    points = {}
    # Both charts keep eight source units per degree before enlargement.
    for sheet in (chart, regional):
        for site in sheet.iter():
            if not (site.get("id") and site.get("x")):
                continue
            name = site.get("id")
            point = (radians((784 - float(site.get("y"))) / 8),
                     radians((float(site.get("x")) - 720) / 8))
            assert points.setdefault(name, point) == point, name
    # Read the two approaches to the last rock from the boatman's sketch.
    north = re.search(r"D Door\s+— (\d+) — mound — (\d+) — Back of a Man\s+\\\s+\\ (\d+)", fan)
    west = re.search(r"H Heel — (\d+) — old court — (\d+)", fan)
    assert north and west
    branches = [sum(map(int, leg.groups())) for leg in (north, west)]
    assert branches == [262, 252]
    rock = regional.find(".//*[@id='rock']")
    assert rock is not None
    x, y = rock.get("x"), rock.get("y")
    for sheet in (chart, regional):
        assert any(f"M1403 571L{x} {y}" in line.get("d", "") for line in sheet.iter())
    routes = (
        ("venn mavi enno vaia pearhook sile wick", [360, 160, 175, 265, 180, 80]),
        ("mavi usk reed venn pela usk", [680, 730, 640, 510, 80]),
        ("usk latch thumb doura keel sut veh koro yaret", [520, 640, 820, 180, 220, 1200, 1700, 1600]),
        ("steps mouths bride poru ilaun ossul toran white-steps", [840, 650, 120, 280, 390, 340, 240]),
        ("reed naul", [1480]),
        ("doura isker", [480]),
        ("veh nuru ihal yom chiri", [240, 250, 280, 330]),
        ("veh sani door heel luru koro", [350, 310, 320, 380, 340]),
        ("door rock heel", branches),
    )
    for line, lengths in routes:
        names = line.split()
        for here, there, limit in zip(names[:-1], names[1:], lengths, strict=True):
            a, x = points[here]
            b, y = points[there]
            angle = acos(sin(a) * sin(b) + cos(a) * cos(b) * cos(x - y))
            assert 0 < degrees(angle) * 61 <= limit, (here, there, limit)
    print(f"Verified {sum(len(legs) for _, legs in routes)} passages on the wide and regional charts.")


def check_crossings(pages, players, referees):
    """Compare the two historical schedules with the printed passage ranges."""
    legs = re.findall(r"^\| [^|]+ \| \d+ km \| (\d+)–(\d+)(?: days)? \| (\d+)–(\d+) \|",
                      pages[players / "far.md"], re.M)
    assert len(legs) == 3, legs
    outward = [sum(int(leg[i]) for leg in legs) + 2 for i in (0, 1)]
    home = [sum(int(leg[i]) for leg in legs) + 2 for i in (2, 3)]
    assert f"{outward[0]}–{outward[1]} days east, {home[0]}–{home[1]} back" in pages[players / "far.md"]
    ship = re.findall(r"^\| (\d+)–(\d+) \| (?:Aloa to Enno|Enno to Mavi|Mavi to Venn),",
                      pages[referees / "first-gardens.md"], re.M)
    assert len(ship) == 3
    enno, mavi, venn = [int(end) - int(start) for start, end in ship]
    wave = pages[referees / "wave.md"]
    news = re.findall(r"\| Summer ([\d–]+)\.", wave)
    assert "daylight on **18**" in wave and "nine to fourteen back in summer" in pages[players / "atlas.md"]
    island = 18 + enno + 1 + mavi
    early, late = island + 1 + 9, island + 1 + 14
    assert news == [str(18 + enno), str(island), str(island + 1 + venn), f"{early}–{late}",
                    f"{early + 1 + outward[0]}–{late + 1 + outward[1]}"], news
    print("Verified the eastern crossing in both directions and five news arrivals.")


def check(root):
    players = root / "world"
    referees = root / "gm-only/world"
    pages = {}
    anchors = {}
    dated = {"doors", "jars", "line", "beach", "needle", "brush", "aloa", "bluff", "second", "ledge", "awning", "lun", "escort", "loft", "cart", "curd"}
    for shelf, names in (
        (players, "README aloa atlas awning beach bluff brush cart cuff curd danel devotions doors escort far figs gleam hiring history index isker jars ledge line loft lun needle olt ovens people pilot rainward red roads roots second sedge sheets sky tair trade wonders"),
        (referees, "README annals atlas bell-sand cards company congress currents dancers deeps devotions eclipse editorial field-notes first-gardens forest frontiers hesh house incomes inlets "
                   "index islands keel keth kings low meridian mills moth mothers namar north orra painters rainward readings rusk school soundings teeth tributary uplands wave wilds yaret year"),
    ):
        expected = {shelf / (name + ".md") for name in names.split()}
        assert set(shelf.rglob("*.md")) == expected, shelf
        for page in sorted(expected):
            body = page.read_text(encoding="utf-8")
            if shelf == players and page.stem in dated | {"pilot"}:
                assert "](" not in body and "https:" not in body, page
            assert r"\n\n" not in body, page
            pages[page] = body
            count = 0
            for number, line in enumerate(body.splitlines(), 1):
                cells = line.count("|") if line.startswith("|") else 0
                assert not cells or not count or count == cells, (page, number)
                count = cells
            anchors[page] = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                             for h in re.findall(r"^#+ (.+)$", body, re.M)}
            if shelf == players:
                assert not re.search(r"referee|gm.only|unattended|the chief of the outriders|"
                                     r"a dozen mares arrived|a floating horse pen|"
                                     r"seff wants to keep|by first frost", body, re.I), page
            else:
                assert re.search(r"GM |referee", body.split("\n\n", 2)[1], re.I), page

    # Compare the road strip to the players' day stages in both distance and time.
    road = re.findall(r"^\| [^|]+ \| (\d+) \| (\d+) \|", pages[players / "ovens.md"], re.M)
    strip = (players / "namar.svg").read_text(encoding="utf-8")
    distance = days = 0
    for km, moving in road:
        distance += int(km)
        days += int(moving)
        assert f">{distance} / {days}</text>" in strip
    assert (distance, days) == (400, 21)
    water = re.findall(r"^\| [^|]+ \| (\d+) \| (\d+)–(\d+) \| (\d+)–(\d+) \|",
                       pages[players / "figs.md"], re.M)
    assert [sum(map(int, column)) for column in zip(*water)] == [1700, 40, 60, 85, 110]
    east = re.findall(r"^\| [^|]+ \| (\d+) km \| (\d+)–(\d+)(?: days)? \| (\d+)–(\d+) \|",
                      pages[players / "red.md"], re.M)
    assert [sum(map(int, column)) for column in zip(*east)] == [1100, 64, 81, 44, 57]
    check_crossings(pages, players, referees)

    # This directory card is safe to share without opening the present-day atlas.
    sheet_links = re.findall(r"\]\(([^)]+)\)", pages[players / "sheets.md"])
    assert sorted(sheet_links) == sorted(name + ".md" for name in dated)

    # Route times in the rival boatmen's accounts must still add up to the survey.
    legs = re.findall(r"^\| (\d+) to (\d+) \|[^|]+\| ([0-9–]+) \| ([0-9–]+) \|",
                      pages[players / "olt.md"], re.M)
    assert [a for a, _, _, _ in legs] == ["0", "54", "114", "168", "224", "282", "342"]
    assert [b for _, b, _, _ in legs] == [a for a, _, _, _ in legs[1:]] + ["420"]
    survey = next(row for row in pages[referees / "forest.md"].splitlines()
                  if row.startswith("| The Mouths,"))
    diagram = (players / "olt.svg").read_text(encoding="utf-8")
    for direction, totals in ((2, (8, 12)), (3, (20, 30))):
        costs = [leg[direction].split("–") for leg in legs]
        assert tuple(sum(int(pair[i]) for pair in costs) for i in (0, -1)) == totals
        span = "–".join(map(str, totals))
        assert span + " days" in survey.split("|")[direction]
        assert span + " moving days" in diagram

    charts = {players / "orvel.svg", players / "routes.svg",
              players / "wide.svg", players / "crossing.svg", players / "tair.svg",
              players / "olt.svg", players / "namar.svg", referees / "market.svg"}
    assert set(players.rglob("*.svg")) | set(referees.rglob("*.svg")) == charts
    for chart in charts:
        tree = ElementTree.parse(chart)
        if chart.name == "wide.svg":
            check_passages(tree, ElementTree.parse(players / "namar.svg"), pages[referees / "low.md"])
        ids = [node.get("id") for node in tree.iter() if node.get("id")]
        assert len(ids) == len(set(ids)), chart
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
                "https://pubmed.ncbi.nlm.nih.gov/26774785/",
                "https://www.washington.edu/news/2018/04/03/bowhead-whales-the-jazz-musicians-of-the-arctic-sing-many-different-songs/",
                "https://oceanservice.noaa.gov/facts/upwelling.html",
                "https://eros.usgs.gov/earthshots/oxbow-lakes",
                "https://www.metmuseum.org/art/collection/search/545194",
                "https://repository.si.edu/server/api/core/bitstreams/df1a0c73-a7d5-47e6-a3b4-0cd978727a68/content",
                "https://repository.si.edu/server/api/core/bitstreams/e4578d7e-dda8-4112-ad27-f75466f35f7c/content",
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
