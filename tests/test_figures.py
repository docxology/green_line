"""Figure builders: deterministic SVG output, registry written."""

from __future__ import annotations

import hashlib
import json
import os
import re
import pytest
import xml.etree.ElementTree as ET
from pathlib import Path

from green_line.figures import (
    GRAY,
    GREEN,
    MINT,
    PAPER,
    build_figures,
    figure_registry,
    green_line_cover_svg,
    growth_cards_svg,
    marker_matrix_svg,
)


def test_build_figures_deterministic(tmp_path: Path) -> None:
    first = build_figures(tmp_path)
    digests1 = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in first}
    second = build_figures(tmp_path)
    digests2 = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in second}
    assert digests1 == digests2
    assert len(first) == 5


def test_figures_are_valid_svg(tmp_path: Path) -> None:
    paths = build_figures(tmp_path)
    for path in paths:
        if path.suffix != ".svg":
            continue
        text = path.read_text(encoding="utf-8")
        assert text.startswith("<svg ")
        assert text.rstrip().endswith("</svg>")
        assert 'xmlns="http://www.w3.org/2000/svg"' in text


def test_figure_registry_file_written(tmp_path: Path) -> None:
    build_figures(tmp_path)
    registry = json.loads(
        (tmp_path / "output" / "figures" / "figure_registry.json").read_text(
            encoding="utf-8"
        )
    )
    assert registry["record_count"] == 11
    assert len(registry["figures"]) == 4


def test_cover_registered_and_rasterized(tmp_path: Path) -> None:
    build_figures(tmp_path)
    png = tmp_path / "output" / "figures" / "green_line_cover.png"
    assert png.exists() and png.stat().st_size > 0
    registry = json.loads(
        (tmp_path / "output" / "figures" / "figure_registry.json").read_text(
            encoding="utf-8"
        )
    )
    cover = [e for e in registry["figures"] if e["label"] == "fig:green-line-cover"]
    assert len(cover) == 1
    assert len(cover[0]["png_sha256"]) == 64
    assert cover[0]["png_sha256"] == hashlib.sha256(png.read_bytes()).hexdigest()


def test_built_registry_cover_entry_matches_figures_entry(tmp_path: Path) -> None:
    build_figures(tmp_path)
    registry = json.loads(
        (tmp_path / "output" / "figures" / "figure_registry.json").read_text(
            encoding="utf-8"
        )
    )
    figures = registry["figures"]
    cover = registry["cover"]
    matching = [entry for entry in figures if entry["label"] == "fig:green-line-cover"]
    assert len(matching) == 1
    assert cover == matching[0] == figures[-1]
    svg = tmp_path / "output" / "figures" / "green_line_cover.svg"
    png = tmp_path / "output" / "figures" / "green_line_cover.png"
    assert cover["sha256"] == hashlib.sha256(svg.read_bytes()).hexdigest()
    assert cover["png_sha256"] == hashlib.sha256(png.read_bytes()).hexdigest()


def test_missing_converter_fails_instead_of_claiming_a_cover(tmp_path):
    previous = os.environ["PATH"]
    try:
        os.environ["PATH"] = str(tmp_path)
        with pytest.raises(RuntimeError, match="rsvg-convert is required"):
            build_figures(tmp_path)
    finally:
        os.environ["PATH"] = previous
    assert not (tmp_path / "output" / "figures" / "green_line_cover.png").exists()


def test_growth_card_multiline_title_does_not_overlap_body():
    nodes = list(
        ET.fromstring(growth_cards_svg()).iter("{http://www.w3.org/2000/svg}text")
    )
    title_end = next(n for n in nodes if n.text == "language")
    body_start = next(n for n in nodes if n.text == "Flag observations phrased as")
    assert float(body_start.attrib["y"]) - float(title_end.attrib["y"]) >= 30


def test_marker_matrix_chip_geometry_is_legible_and_non_overlapping():
    namespace = "{http://www.w3.org/2000/svg}"
    root = ET.fromstring(marker_matrix_svg())
    chips = [
        rect for rect in root.iter(namespace + "rect") if rect.attrib.get("rx") == "15"
    ]
    assert chips
    rows: dict[str, list[tuple[float, float, str]]] = {}
    for chip in chips:
        y = chip.attrib["y"]
        start = float(chip.attrib["x"])
        end = start + float(chip.attrib["width"])
        rows.setdefault(y, []).append((start, end, chip.attrib["fill"]))
    for y, row in rows.items():
        tag_right = max(end for _, end, fill in row if fill == GRAY)
        marker_left = min(start for start, _, fill in row if fill == MINT)
        assert tag_right < marker_left, (y, tag_right, marker_left)
    labels = [
        node
        for node in root.iter(namespace + "text")
        if node.attrib.get("text-anchor") == "middle"
    ]
    assert labels
    for label in labels:
        assert float(label.attrib["font-size"].removesuffix("px")) >= 12


def test_cover_solid_marker_count_matches_description():
    namespace = "{http://www.w3.org/2000/svg}"
    root = ET.fromstring(green_line_cover_svg())
    circles = list(root.iter(namespace + "circle"))
    solid = [
        circle
        for circle in circles
        if circle.attrib["fill"] == GREEN and circle.attrib["stroke"] == PAPER
    ]
    hollow = [
        circle
        for circle in circles
        if circle.attrib["fill"] == PAPER and circle.attrib["stroke"] == GREEN
    ]
    numbers = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
    }
    desc = root.find(namespace + "desc").text or ""
    alt_text = next(
        figure["alt_text"]
        for figure in figure_registry()["figures"]
        if figure["label"] == "fig:green-line-cover"
    )
    for text in (desc, alt_text):
        solid_match = re.search(r"through (\w+) solid markers", text)
        hollow_match = re.search(r"through (\w+) hollow markers", text)
        assert solid_match is not None and hollow_match is not None
        assert len(solid) == numbers[solid_match.group(1)]
        assert len(hollow) == numbers[hollow_match.group(1)]
