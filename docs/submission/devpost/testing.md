QUICK LINKS
- Demo video (2:55), the same flow as below: https://youtu.be/VdsZnRQ_pV8
- Source code: https://github.com/duongnq2798/sightline
- Install steps with copy buttons: https://github.com/duongnq2798/sightline#run-it-locally
- User guide and fixes for common problems: https://github.com/duongnq2798/sightline/blob/main/docs/USER_GUIDE.md

No credentials, accounts or API keys are needed. The GRID data licence does not allow hosting the data or anything derived from it, so Sightline runs on your machine and builds its database from the official data repository.

YOU NEED
Python 3.14 or newer, Node 22.12 or newer (24 was tested), Git, about 5 GB of free disk. About 20 minutes, most of it waiting.

INSTALL
1. Get both repositories into the same parent folder:
   git clone https://github.com/duongnq2798/sightline.git
   git clone --filter=blob:none --sparse https://github.com/cloud9esports/stl-hackathon-2026-grid-starter.git
   cd stl-hackathon-2026-grid-starter
   git sparse-checkout set val val-ability-supplements meta
   cd ../sightline
2. Install Sightline:
   Windows: py -3.14 -m venv .venv   macOS or Linux: python3.14 -m venv .venv
   Activate it. Windows PowerShell: .venv\Scripts\Activate.ps1   macOS or Linux: source .venv/bin/activate
   pip install -e ".[dev]"
   cd web
   npm ci
   npm run build
   cd ..
   python -m sightline check
   The last command should print "data dir : ... OK".
3. Build the database, about 10 minutes on 8 cores:
   python -m sightline build
   Optional, about 1 minute, so the first pages open at once:
   python -m sightline warm
4. Start it and open http://127.0.0.1:8765
   python -m sightline serve

WHAT TO TRY (about 5 minutes)
1. It opens on NRG, the team Cloud9 met most in the data. Pick Haven.
2. Click the top finding, "Toxic Screen lineup at A Sewer". The map shows the cast spot and the aim. The panel shows 30/41 rounds, the 95% interval, the league rate and the count per game.
3. Click any round in its list to open the replay, and drag the timeline.
4. Pin two findings, open Match sheet, press Print.
5. Open Utility, Operator and Attack for everything behind the board.
6. Switch the team to Cloud9 and pick Lotus: the board becomes "Your tells". Look for Shear by the attacker spawn. Then switch Games from All to Last 10: the top line changes from 13 games to the last 10 of 13, and the counts change with it.
7. Click "What it can't see" at the top for the limits.

CHECKS
- python -m pytest: 433 tests on synthetic matches, no GRID data needed.
- In web/: npm test runs 139 frontend tests.
- python -m sightline check: nine rules on the real database, and it fails if a licensed data file is tracked by Git.
- In PyCharm: api.http calls every API route with the HTTP Client (environment "local") and checks each answer.

IF SOMETHING GOES WRONG
- "GRID data not found": the data folder is not next to the sightline folder. Move it, or set STL_DATA_DIR to its path.
- "requires a different Python" or "No module named zstandard": the Python in use is older than 3.14.
- "Activate.ps1 cannot be loaded": run Set-ExecutionPolicy -Scope Process RemoteSigned in that window, then activate again.
- Port 8765 is taken: python -m sightline serve --port 8766
