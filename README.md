# 2027 Planner

A small, local web-based planner for tracking monthly goals, daily tasks, moods,
habits, water, and notes.

## Requirements

- Python 3
- A modern web browser
- Internet access for the Caveat and Nunito fonts; the planner itself uses only
  Python's standard library

## Run

From this directory, start the planner:

```powershell
python planner.py
```

Running the command starts the planner locally and opens it in your default
browser. Keep the terminal open while using it and press `Ctrl+C` to stop the
server.

## Data and privacy

Planner entries are saved locally to `planner_2027_data.json` beside the script.
That file is ignored by Git so personal entries are not included when publishing
the project. Back it up separately if you want to preserve your planner data.

## Project files

```text
planner.py                 Application and embedded web interface
planner_2027_data.json     Local planner data (created/updated when used; not tracked)
```
