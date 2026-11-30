# Profile automation

This is the `hemanth-reddy18/hemanth-reddy18` profile repository. The generated catalogue and SVG snapshots are refreshed with GitHub Actions; the separate clock page runs in the browser.

## Refresh behavior

- `.github/workflows/profile-sync.yml` runs every 30 minutes, on manual dispatch, and when its workflow or generator changes. Scheduled runs can be delayed by GitHub.
- `scripts/update_profile.py` uses the official GitHub REST API and the workflow-provided `GITHUB_TOKEN`. No personal access token or secret is needed.
- Only the content between `PROJECTS` and `STACK` markers is generated in the README. The rest can be edited by hand.
- Eligible repositories are public, owned, non-archived, enabled, non-fork repositories. The profile repository itself is excluded. Current real descriptions, primary languages, stars, pushed dates, and homepage links are shown where available.
- If the API request fails, the script exits before changing the README or assets. Generated files are committed only when their content changed. Bot commits do not trigger another sync run.

The scheduled clock snapshot is updated every 30 minutes and uses India Standard Time (UTC+05:30). GitHub README content cannot run JavaScript; the live clock at [hemanth-reddy18.github.io/hemanth-reddy18](https://hemanth-reddy18.github.io/hemanth-reddy18/) updates every second in the visitor's browser.

## GitHub setup

The workflow needs Actions enabled and permission to write repository contents. Its workflow declares only `contents: write`. If repository policy blocks bot pushes, use a pull-request workflow or adjust that repository policy. Avoid enabling another workflow that also rewrites these generated files.

The companion page is in `docs/`. To publish it, open **Settings → Pages**, set the source to **Deploy from a branch**, select `main` and `/docs`, and save. GitHub Pages settings cannot be enabled by a repository contents commit alone. If the page is unavailable, check this setting and the Pages deployment status under **Actions**.

## Local refresh and checks

Python 3.9 or newer is sufficient; the generator uses only the standard library.

```sh
python scripts/update_profile.py
python -m unittest discover -s tests -v
node --test tests/test_clock.js
```

The browser clock test uses Node.js 18 or newer and checks second-boundary alignment, IST midnight rollover, and recovery after a hidden tab. The generator accepts `--bootstrap` to rebuild designed SVGs without making API requests, while leaving the README project catalogue in its current bootstrap state.
