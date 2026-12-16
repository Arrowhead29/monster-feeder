#!/usr/bin/env python3
"""Writes the web page version of the game, for trying changes in a browser or an artifact.

    python3 Tools/web_version.py monster-feeder.html

The app and the web page share game.html. The only difference is the font: the app bundles it,
and a single web page has to load it from Google Fonts.
"""
import sys
from pathlib import Path

source = Path(__file__).resolve().parent.parent / "MonsterFeeder" / "Game" / "game.html"
bundled = '<style>\n@font-face{font-family:"Lilita One";src:url("LilitaOne.woff2") format("woff2")}\n'
linked = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lilita+One&display=swap">\n<style>\n'
page = source.read_text()
if page.count(bundled) != 1:
    sys.exit("game.html's @font-face line has changed; update Tools/web_version.py to match")
Path(sys.argv[1]).write_text(page.replace(bundled, linked))
