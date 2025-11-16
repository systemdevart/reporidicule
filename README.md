# RepoRidicule

RepoRidicule produces tongue-in-cheek stats about any Git repository. Point it at a project and it will mine the commit history for coffee-fueled habits, bus factors, TODO archaeology, and more; when you're done you can export a JSON blob or let the `HumorousReporter` format everything as a Markdown roast.

## Features
- Weekend warriors, night-owl index, and other time-based metrics
- Commit size, churn champions, TODO/FIXME ratios, and file extension breakdowns
- Emoji leaderboard and top bigrams harvested from commit messages
- Markdown reporter that turns raw statistics into readable summaries
- Works with both local paths and public GitHub HTTPS URLs (e.g. `https://github.com/systemdevart/browser-toolkit`)

## Getting Started
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

Analyze a local repository and print the stats to stdout:

```bash
python -m reporidicule.main --repo /path/to/repo
```

Generate a Markdown anniversary report from a public GitHub repository URL:

```bash
python -m reporidicule.main \
  --repo https://github.com/systemdevart/browser-toolkit \
  --markdown -o report.md
```

Export JSON for downstream tooling:

```bash
python -m reporidicule.main -r /path/to/repo -o stats.json
```

You can also run a single analysis via `--analysis`, enable verbose logging with `--verbose`, or feed the JSON into `HumorousReporter` yourself if you want custom formatting.

## Notes
- Repositories provided via HTTPS URLs are cloned into a temporary directory that is cleaned up automatically once the process exits.
- GitPython and the system `git` executable must be installed for cloning and log parsing to work.
- Private repositories referenced by URL must be accessible with whatever credentials your environment provides to Git.
