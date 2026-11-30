# Setting up your machine

Owner: DevOps and Environment Lead. Takes about 15 minutes the first time.

## 1. Install the tools

| Tool | Get it from | Check it works |
| --- | --- | --- |
| Python 3.10 or newer | python.org (Windows: tick **Add python.exe to PATH**) | `python --version` |
| Git | git-scm.com | `git --version` |
| VS Code | code.visualstudio.com, then add the **Python** and **Django** extensions | — |

Anaconda is not needed. If your laptop cannot run Python, use Google Colab (section 5).

## 2. Get the code

```bash
git clone https://github.com/<your-org>/cleartrack.git
cd cleartrack
```

## 3. Create a virtual environment and install

```bash
python -m venv .venv
# Windows (PowerShell):  .venv\Scripts\Activate.ps1
# Windows (cmd):         .venv\Scripts\activate.bat
# macOS / Linux:         source .venv/bin/activate
pip install -r requirements-dev.txt
```

Your prompt now starts with `(.venv)`. Activate it again every time you open a new terminal.

## 4. Create the database and run

```bash
python manage.py migrate      # creates db.sqlite3 and loads the grading scale
python manage.py seed_demo    # fictional students, officers and results
python manage.py runserver
```

Open http://127.0.0.1:8000. Demo password: `ClearTrack#2026`. Usernames are listed in the README.

To start again from an empty database, delete `db.sqlite3` and repeat step 4.

## 5. Google Colab (no install)

Open `notebooks/ClearTrack_on_Colab.ipynb` in Colab (File → Upload notebook, or open it from GitHub). Run the cells in order. It installs Django, runs the tests and gives you a link to the running app. Colab sessions reset after a while, so treat it as a demo and test environment, not where you keep work.

## 6. Before every pull request

```bash
ruff check .
ruff format .
python manage.py test
```

## Common problems

| Problem | Fix |
| --- | --- |
| `python` not found on Windows | Reinstall Python with **Add to PATH** ticked, or use `py` instead of `python` |
| PowerShell blocks `Activate.ps1` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once |
| `no such table` error | You skipped `python manage.py migrate` |
| CSRF error when logging in on Colab or a server | Set `DJANGO_CSRF_TRUSTED_ORIGINS` to the site's https address |
