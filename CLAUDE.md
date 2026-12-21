# Monster Feeder

A feeding game for little kids. The monster is on the TV, the food is on the phone, and you flick it from one to the other.

Native Swift (SwiftUI, with UIKit where it's needed), iOS 17 and later, no third-party packages. Made from Kyle's app-starter repo.

## Layout

- `MonsterFeeder/App/`: the app's entry point, `AppInfo` and `AppSettings` (preference keys).
- `MonsterFeeder/Kit/`: shared pieces that come with every app.
  - `Style.swift`: glass panels, button styles, settings icons.
  - `Keyboard.swift`: `.keyboardDismissButton()`. Put it in every NavigationStack with a text field, sheets included.
  - `Haptics.swift`: `Haptics.shared.play(.click)`.
  - `Duo.swift`: `DuoPanes` for two panes either side of the fold, and `.onDuoHinge`.
  - `TVDisplay.swift`: `TVDisplay.shared.show { … }` puts any view on a connected TV.
- `MonsterFeeder/Views/HomeView.swift`: the game edge to edge, and what goes on the TV.
- `MonsterFeeder/Game/`: the game.
  - `game.html` is the whole game: drawing, physics, foods, reactions and synthesised sounds, in one file with no libraries.
  - `voice.json` is his packed voice. Don't edit it, and don't make it a `.js` file: Xcode may leave those out of the app.
  - `GameView.swift` hosts it in a web view, passes messages between the two screens, and turns the game's events into haptics.
- `Tools/art.py`: `sheets` draws every pose, food, hat and prize large, to check them; `icon` redraws the app icon from him.
- `Tools/web_version.py`: writes the web page version of `game.html`, for the artifact Kyle tries changes in first.
- `Tools/tests/`: checks to run before shipping (see Testing).
- `Config/Info.plist`: only what the build settings can't hold.

The Xcode project picks up new files in `MonsterFeeder/` by itself, so never edit the project file to add one.

An app that talks to other devices on the Wi-Fi needs `NSLocalNetworkUsageDescription` in `Config/Info.plist`, plus `NSBonjourServices` for anything it finds by Bonjour. An app that uses the camera, microphone or similar needs that permission's text too, or iOS closes it.

## How the game works

- It's for kids 2 to 6: nothing to read, no timers, and no way to lose. Keep it that way.
- Nothing that has a child shake, tilt or carry the phone around. Kyle doesn't want an expensive phone dropped.
- Two modes, picked on the start screen with picture buttons. **Free Play** is the original: he eats anything. **Order Up** is the game. Holding the home button goes back to the start.
- **Order Up:** he asks for something out loud and in a thought bubble: a food (`match`), a color (`color`), a number of one food (`count`), a first letter (`letter`), what comes next (`pattern`), the big or little one (`size`), anything but one food (`not`), or something round or long (`shape`). Five orders make a meal, which ends in the big burp and a new hat.
  - **A game is one day:** breakfast, lunch and dinner (`COURSES`), with the window's sky to match, then `party`, a prize that flies to the shelf, `bedtime` and "The End". `PRIZES` has eight; the shelf remembers how many he's won.
  - `SKILL` lists the steps. Two clean orders in a row move up one, two with mistakes move down one, and nothing on screen says so. About half the orders come from the current step and the rest from the six before it. Only add steps at the end: the step is saved as a number.
  - A wrong food is named and handed back, and the right one wiggles; a second mistake also fades the others. Keep this milder than the right answer's reaction, or kids pick wrong on purpose.
  - The screen with the monster runs the orders (`newOrder`, `judge`, `settle`) and tells the tray what to lay out (`table`, `clue`).
  - Letters use what he calls each food (`LETTER`), and `ALSO` (a string of letters per food) keeps out wrong answers a child could argue for, like "noodles" for spaghetti. Cheese and the cheeseburger are left out because their C sounds like "ch".
  - `size` lays out one food at two or three sizes from `GROW` and asks for the big or little one (biggest or littlest with three). A plate's `z` is its size, and it travels with a throw and in `table` and `clue`.
  - `SHAPE` lists only foods nobody could argue are round or long. The bubble shows the shape sorter hole it would fit. `not` shows the food under a no sign, and any other food is right.
  - Ideas for later: adding ("I have two, I want five"), rhymes, and monster friends as prizes.
- **His voice** is one mp3 per line in `Voice/`; `Voice/lines.py` lists them. `Tools/make_voice.py` generates any that are missing, and `Tools/pack_voice.py` packs them into `voice.json`. Kyle may record his own: same file names, then pack again. He found the first, deeper voice a little scary, so it's now high, sing-song and wobbly. `Tools/goofy.py` has the styles.
- It has three roles, set by `GAME_ROLE` and changed live by `setRole`. `solo` is everything on one screen. When a TV connects, the TV runs `tv` (just the monster) and the phone switches to `tray` (just the food).
- The screens talk through `post()` and the `ON` table of messages. A throw leaves the phone as `throw`; the TV answers `ate` or `back`, and `back` drops the food onto its plate again.
- **To add a food:** draw it in `FOOD` (about 96 units across, never past 64 from the middle, in the style below), give it a crumb color in `CRUMB`, and a reaction in `DO` under the same name. Add it to `lines.py` and make its clips. If it's plainly one color, add it to `COLORS`. New sounds go in `SOUND`, and `BUZZ` says which ones the phone should also tap out.
- About 8% of throws miss and hit him on the head (`misses()`), never twice in a row.
- Reactions change him through the pose `P` (defaults in `NOPOSE`). `fat` (the cheeseburger) widens his body most at the belly, with his arms and feet moving out to match, and only as far as the screen has room for. `dog` and `flap` are the hot dog's ears, `cross`, `frost` and `lick` the cupcake's, `noodle` and `sauce` the spaghetti's, and `cob` with `hx` the corn, which his hands follow.
- In Free Play, every sixth food ends in a big burp and a new hat.
- **The phone plays every sound, the TV's included.** No one touches the TV's web view, and on a real iPhone it stayed silent, so `tv` sends each sound to the phone as a `sound` message.
- Sound may only start when a finger lifts, never on touch-down, and a silent clip has to loop underneath or iPhones mute it in silent mode. Don't simplify `wakeAudio()`.
- No flashing lights: the disco's lights drift on purpose.

## The art

Kyle asked for it to look professional and polished but still kid friendly and playful. Everything shares one style, so keep to it:

- Light comes from the upper left. Each thing has a gradient fill, a soft shade at the lower right and one clean highlight.
- Each has a smooth outline in a dark shade of its own color, never black: 3 wide on foods, 5 on him and about 4 on hats.
- `inked(outline, fill, path, inside)` does the outline and fill, and clips anything drawn `inside`. `glow` and `fade` are gradients, `cord` is an outlined line, and `gloss`, `shade`, `leaf` and `cherry` are the finishing touches.
- Parts of him that join are drawn under one outline (`joined`), so no line crosses where they meet.
- Teeth start on the lip's own curve. Nothing on his face may float: Kyle spotted a tooth that did.
- He changes color through `skin()`, which tints his outline and shading too. Use `pal` for anything that's part of him.
- Foods are drawn once per size and then stamped (`food(k)`). In the game, call that and not `FOOD[k]()`.
- Fire and puffs are drawn together in `drawClouds`, layer by layer, so they join into one flame or cloud.
- After changing art, run `Tools/art.py sheets` and look. If he changed, run `Tools/art.py icon` too.

## Testing

These play the real `game.html` in a test browser. They need Python's `playwright` (with Chromium) and `Pillow`.

- `Tools/tests/day.py`, and again with `tv`: plays a whole day to The End and checks thousands of orders. Run both after any change to the game.
- `Tools/tests/sound.py` and `Tools/tests/tv_sound.py`: his voice, mute, every clip and every reaction's sound. Run both after touching sound or the two-screen messages.
- `Tools/tests/reactions.py`: pictures of every reaction, to look over after an art change.

A pass ends with an empty `errors []` and nothing listed as bad or silent. They can't show what only a real iPhone or TV does: silent mode, the AirPlay delay, or how his voice comes across.

## Ideas Kyle hasn't picked from yet

He passed on these, so don't offer them again: his bedtime routine (teeth, bath), blowing out candles into the mic, a color hunt with the camera, feelings, shake to dance, photos on the fridge, and a garden that grows overnight.


1. Feed him a kid's own drawings, from a photo.
2. A Christmas makeover.
3. Saying the child's name, and family recordings for his voice.
4. Secret combos: two foods in a row that set off something special.
5. Monster friends who visit.
6. Prizes you can play with.
7. Adding and memory games in Order Up.
8. A sneaky dad mode.
9. Two players.
10. A grown-ups page.

## Building and shipping

There's no Mac. Everything compiles on GitHub's `xcode-27` runners.

- **Every push to main** compiles the app unsigned (`.github/workflows/ios.yml`). Follow it with `gh run watch <id> --exit-status`, and read a failure with `gh run view <id> --log-failed`.
- **TestFlight** builds run from the **app-starter** repo, which holds the signing secrets. Attach it with push access too, then:

  ```
  gh workflow run ship.yml -R Arrowhead29/app-starter --ref main -f repo=monster-feeder
  ```

- The first Ship for a new app registers `app.monster-feeder.ios` and stops, because only Kyle can make the app's record in App Store Connect. The run's summary has the steps. After that, every run ships.
- The repo has to stay public: the `xcode-27` runners are free for public repos, and Ship can't read a private one.

## Working with Kyle

- Keep answers terse and direct.
- **Commit and ship without asking.** Kyle has given standing permission: push to main, wait for the compile to pass, then run Ship. Don't stop to ask first, and don't report build numbers.
- He tests on a real **iPhone Duo** and an iPad Pro. Say plainly what hasn't been tried on a device.
- Look up unfamiliar hardware and new iOS APIs rather than guessing.
- Secrets live only in app-starter's GitHub secrets, and Kyle sets them himself. Never ask for their values in chat.
- Never accept Apple's or anyone else's agreements or terms on his behalf.
- No running costs: no servers or paid services unless he says so.

## Design

- Clean and Apple-like. Premium, but not overdone.
- It has to work well on both Duo screens. The cover screen is about 466×678pt; the open inner screen is about 951×669pt with the fold down the middle. Nothing important sits on the fold.
- Held sideways, the Duo keeps the time and battery in a column down the right edge, so respect the right-hand safe area.
