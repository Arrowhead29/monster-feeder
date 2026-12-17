"""Shared by the checks: serves the game from this repo to a test browser at http://x.test/game.html."""
import pathlib, tempfile

GAME = pathlib.Path(__file__).resolve().parents[2] / 'MonsterFeeder' / 'Game'
OUT = pathlib.Path(tempfile.gettempdir()) / 'monster-feeder'
OUT.mkdir(exist_ok=True)
VOICE = OUT / 'voice.js'
VOICE.write_text('window.VOICE=' + (GAME / 'voice.json').read_text() + '\n')


def serve(context, voice=True):
    def answer(route):
        url = route.request.url
        if 'x.test' not in url or ('voice.js' in url and not voice):
            return route.abort()
        route.fulfill(path=VOICE if 'voice.js' in url else GAME / (url.split('/')[-1] or 'game.html'))
    context.route('**/*', answer)
