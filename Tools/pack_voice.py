#!/usr/bin/env python3
"""Packs Voice/*.mp3 into MonsterFeeder/Game/voice.json, which the app hands to the game."""
import base64
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
clips = {p.stem: base64.b64encode(p.read_bytes()).decode() for p in sorted((root / "Voice").glob("*.mp3"))}
out = root / "MonsterFeeder" / "Game" / "voice.json"
out.write_text(json.dumps(clips, separators=(",", ":")))
print(f"{len(clips)} clips, {out.stat().st_size / 1e6:.1f} MB")
