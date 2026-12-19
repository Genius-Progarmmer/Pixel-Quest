# Pixel Quest

**[Play the game online]([https://genius-progarmmer.github.io/Nova-Story-Game/](https://genius-progarmmer.github.io/Mario-Story-Game/))**

Pixel Quest is a 50-level platform game made by **Mehrsam**. Play it in your web browser, or download the project to run the separate Python desktop version.

Nova's little brother Eli has been taken by a mysterious signal. Fight across five neon districts, save people, make friends, hunt named crime bosses and beat one different boss in every chapter.

## Features

- 50 missions in 5 chapters, in a **web version** and a **Python version**
- Rooftop levels with open gaps. Falling costs a life
- Four mission types: **kill** a named target, **save** people, **escape** a chase, **hack** a lock
- First-person scenes: shoot the driver of a getaway car, then drive a car, bus or truck, and jump off before it explodes
- A story film at the start, a briefing before every level and a result film after every level
- Three enemy types per chapter (ninjas, suited gunmen, drones and more) and a different boss each chapter
- 200 HP and 3 lives, with a gun (30 damage), a kunai (50 damage, chapters 2 and 3) and a knife (kills in one hit)
- Hero team: Nova, then Eli, Imani and Rex. Press **T** for a slow-motion hero switch
- Eli talks to you (spoken in the browser; spoken in Python if `pyttsx3` is installed)
- Music and sound effects with separate on/off switches and volume sliders
- Three save slots that show your mission and how much of the game you finished, with autosave after each mission
- Developer debug mode that also plays the boss story films

## Screenshots and Gameplay

These images and GIFs were captured from the Python version by an automated script.

### Story film
![intro_1](gameplay/intro_1.png)
![intro_3](gameplay/intro_3.png)
![intro_4](gameplay/intro_4.png)

### Normal level
![Normal level](gameplay/normal_level.gif)

### Boss fight
![Boss fight](gameplay/boss_fight.gif)

### Chapters
![neon_market](gameplay/neon_market.png)
![crane_towers](gameplay/crane_towers.png)
![sky_orbit](gameplay/sky_orbit.png)
![rust_furnace](gameplay/rust_furnace.png)
![dead_network](gameplay/dead_network.png)

### Boss of each chapter
![neon_market_boss](gameplay/neon_market_boss.png)
![crane_towers_boss](gameplay/crane_towers_boss.png)
![sky_orbit_boss](gameplay/sky_orbit_boss.png)
![rust_furnace_boss](gameplay/rust_furnace_boss.png)
![dead_network_boss](gameplay/dead_network_boss.png)

### Missions and finales
![Chase](gameplay/chase.gif)
![aim_driver](gameplay/aim_driver.png)
![aim_shot_first](gameplay/aim_shot_first.png)
![chase_escape](gameplay/chase_escape.png)
![hack_lock](gameplay/hack_lock.png)
![film_getaway](gameplay/film_getaway.png)
![film_car_stopped](gameplay/film_car_stopped.png)
![film_truck_rescue](gameplay/film_truck_rescue.png)
![film_jump_explosion](gameplay/film_jump_explosion.png)
![film_vehicle_shot](gameplay/film_vehicle_shot.png)

### Menus
![menu_with_load](gameplay/menu_with_load.png)
![load_game_slots](gameplay/load_game_slots.png)
![new_game_slots](gameplay/new_game_slots.png)
![pause_menu](gameplay/pause_menu.png)
![sound_settings](gameplay/sound_settings.png)
![hero_wheel](gameplay/hero_wheel.png)
![crane_towers_kunai](gameplay/crane_towers_kunai.png)

## Play in Your Browser

No installation is needed. Just open:

**https://genius-progarmmer.github.io/Nova-Story-Game/**

The game works in modern desktop and mobile browsers. On a phone or tablet, turn your device to **landscape** to play. Your browser stores your progress on that device.

## Run the Python Version

The Python version is a separate desktop game. Follow these steps even if you have never used Python before.

### 1. Download the Project

1. Open the [project page on GitHub](https://github.com/Genius-Progarmmer/Nova-Story-Game).
2. Click the green **Code** button.
3. Choose **Download ZIP**.
4. When it finishes downloading, extract the ZIP file.
5. Open the extracted **Nova-Story-Game** folder.

### 2. Install Python

Python is the program that runs the desktop version of this game.

1. Go to [python.org/downloads](https://www.python.org/downloads/).
2. Download Python 3 for your operating system.
3. Open the downloaded installer and follow the installation steps.
4. On Windows, select **Add Python to PATH** before clicking **Install Now**.
5. After installation, open a terminal (or Command Prompt on Windows) and type `python --version` or `python3 --version`. If a version number appears, Python is installed.

### 3. Install the Game Library and Start the Game

Choose the instructions for your operating system.

#### Windows

1. Open the extracted **Nova-Story-Game** folder in File Explorer.
2. Click the folder's address bar, type `cmd`, and press Enter.
3. Run these commands one at a time:

```bat
py -3 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python pixel_quest\main.py
```

If the `py` command is not found, try using `python` instead of `py -3` in the first command.

#### macOS

1. Open the extracted **Nova-Story-Game** folder.
2. Open Terminal. Type `cd ` (with a space after it), drag the project folder into Terminal, and press Enter.
3. Run these commands one at a time:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 pixel_quest/main.py
```

#### Linux

1. Open the extracted **Nova-Story-Game** folder.
2. Open a terminal in that folder.
3. Run these commands one at a time:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 pixel_quest/main.py
```

The first setup installs Pygame, the library used by the Python game. You only need to create the virtual environment and install the library once. Next time, open a terminal in the project folder, activate the environment, and run the final start command.

## Controls

### Keyboard

| Key | Action |
| --- | --- |
| `A` / `D` or `←` / `→` | Move |
| `Space`, `W` or `↑` | Jump; press again in the air to double jump |
| Double-tap a movement key | Dash |
| `X` | Shoot (gun or kunai) |
| `Z` | Knife |
| `T` | Switch hero (slow motion), then `1`-`4` or click |
| `Esc` | Pause |

### Pause menu (buttons or keys)

`Esc` resume, `T` change hero, `R` restart level, `S` save game, `Q` save and quit, `X` quit without saving, `O` sound settings.

### Mini games

- **Aim:** move the mouse and click.
- **Chase:** steer with `A` / `D` or the mouse.
- **Hack:** repeat the pads with the mouse or keys `1`-`4`.
- **Any film:** `Enter` or a click skips it.

The browser version also has touch controls for phones and tablets, and `M` switches all sound on or off.

## How the Game Works

### Story

Nova's brother Eli is taken by a signal from Crane Tower, and the kids of Neon Market vanish with him. Eli joins you after chapter 1, then Imani and Rex join. Every boss fight ends with a longer story card, and people you save earlier can help you later.

| Chapter | Enemies | Boss | Boss attack |
|---|---|---|---|
| Neon Market | Punk, ninja, suit | The Mask | Fast throws |
| Crane Towers | Suit, guard, ninja | Vera Kade | Missiles |
| Sky Orbit | Drone, astronaut, ninja | Pilot Zero | Drops from the sky |
| Rust Furnace | Welder, raider, sniper | Forge | Fire waves |
| Dead Network | Clone, ninja, suit | Director Crane | All four |

### Missions

| Type | What you do | Finale |
|---|---|---|
| Kill | Take down a named crime boss and his crew | The target flees in a car: shoot the driver in first person within 3 seconds. If anyone is left alive, they shoot you first. |
| Save | Rescue people and drive them to safety | Every enemy must be down, or the vehicle is shot. 1-3 people use a car, 4-6 a bus, 7-8 a truck. You then take a random vehicle, jump off, and it explodes. |
| Escape | Reach the exit | Everyone down: an easy getaway. Someone left alive: a 15 second chase seen from behind. |
| Puzzle | Reach the terminal | Hack the lock by repeating a pattern. Three mistakes restart the level. |
| Boss | Beat the chapter boss | A long story card. |

### Weapons and difficulty

- Chapter 1: gun (30 damage). The Mask crushes it.
- Chapters 2 and 3: kunai (50 damage).
- Chapters 4 and 5: Rex repairs the gun.
- Enemies look ahead and never walk off a roof. Each chapter makes them faster, quicker to shoot and harder-hitting.
- Jumping on an enemy does not kill it.

### Saving

You choose one of three slots when you start. Each slot shows the mission, the percentage you finished and your lives. The game autosaves after each mission and at checkpoints. In the pause menu you can save, save and quit, or quit without saving.

## Tests

> The tests were written for the earlier pipe levels and stomping. They have not been updated for Pixel Quest, so expect failures.

The project includes automated tests for both the Python and browser versions.

**Main test coverage:**
- Game rules, player movement, enemies, bosses and saving
- Level layout and whether the levels can be completed
- Automated playthroughs across all 50 levels
- Browser controls and mobile-sized browser testing
- Checks that make sure tests can detect selected bugs

These tests check many important parts of the game, but they cannot guarantee that every possible bug has been found.

### Run the Tests

From the main project folder, install the Python requirements first. You also need **Node.js** for the browser tests. For the real-browser phone test, install its extra dependencies:

```bash
cd tests
npm install
cd ..
```

Then run the full test suite:

```bash
bash tests/run_all.sh
```

To skip the longer full-playthrough tests:

```bash
bash tests/run_all.sh quick
```

### What Each Test Checks

| Test | What it checks |
| --- | --- |
| `scenarios.py` | Python gameplay situations, including movement, enemies, bosses and saving |
| `static_levels.py` | The layout and placement of objects across all 50 levels and checkpoints |
| `bot_levels.py` | Whether an automated player can cross the terrain in every level |
| `full_playthrough.py` | A continuous automated playthrough from the beginning to the ending |
| `web_tests.js` | Browser game logic and related features without opening a visible browser |
| `web_bot.js` | Automated browser-version playthroughs of the levels |
| `web_browser_test.js` | The game in a real Chromium browser with a phone-sized screen |
| `py_mutation_check.py` and `web_mutation_check.py` | Whether selected tests detect known, deliberately reintroduced bugs |

The full test runner also reports whether each test passed, failed or was not run. A test that was not run should not be counted as a pass.

## Project Structure

```text
index.html          Browser version of the game
pixel_quest/         Python desktop version
  main.py           Starts the Python game
  game.py           Main game logic and screens
  player.py         Player movement and actions
  enemies.py        Enemies and bosses
  companions.py     AI companions
  level.py          Level generation
  world_objects.py  Power generators and checkpoints
  save_system.py    Saving and loading progress
  settings.py       Game settings
  sprites.py        Character drawings
  camera.py         Camera movement
  effects.py        Visual effects
  utils.py          Shared helper functions
  debug_mode.py     Developer debug mode
  theme.py          Signal City look, rooftops, enemies, bosses, weapons
  extras.py         Missions, films, minigames, sound, save slots, pause menu
tests/              Automated tests for both versions
requirements.txt    Python library requirements
gameplay/           gifs and screenshots of the game
```

## Developer Debug Mode

The project has an optional password-protected debug mode for testing individual levels. It is disabled unless you create a local `.env` file using `.env.example`. Do not publish a browser `env.js` file: a password included in a public web page can be viewed by visitors.

## Credits

Made by **Mehrsam**.
