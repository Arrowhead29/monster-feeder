#!/usr/bin/env python3
"""Writes the web page version of the game, for trying changes in a browser or an artifact.

    python3 Tools/web_version.py some-folder/index.html

The app and the web page share game.html, with two differences. The font is bundled in the app and
comes from Google Fonts on the web. His voice is handed over by the app (GameView.swift), and is a
voice.js file next to the page on the web. Publish both files.
"""
import sys
from pathlib import Path

source = Path(__file__).resolve().parent.parent / "MonsterFeeder" / "Game" / "game.html"
bundled = '<style>\n@font-face{font-family:"Lilita One";src:url("LilitaOne.woff2") format("woff2")}\n'
linked = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lilita+One&display=swap">\n<style>\n'
page = source.read_text()
if page.count(bundled) != 1:
    sys.exit("game.html's @font-face line has changed; update Tools/web_version.py to match")
out = Path(sys.argv[1])
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(page.replace(bundled, linked))
(out.parent / "voice.js").write_text("window.VOICE=" + (source.parent / "voice.json").read_text() + "\n")
