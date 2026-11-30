# Install Hemanth Reddy — GitHub profile

1. Back up the existing profile repository before replacing files. Extract this ZIP into the root of a clone of `hemanth-reddy18/hemanth-reddy18`. Keep existing project files and assets unless you intentionally remove them. Do not copy the ZIP itself into the repository.
2. Review `README.md` and `scripts/update_profile.py`. Only the marked project section is rewritten automatically. The rest remains editable. Public owned repositories appear in reverse pushed-date order; forks, archives, disabled repositories, private repositories and the profile repository are excluded. The stack is a manually editable selection.
3. Review and disable any older workflow that rewrites README.md or these new profile assets, so it does not conflict with `profile-sync.yml`.
4. Commit the files and push to the repository's default branch. In GitHub Actions, enable workflows if needed, select **Refresh profile**, and click **Run workflow**. It requests only repository contents write permission; no personal access token is required. If branch protection or organization policies prevent direct bot pushes, allow the workflow appropriately or use a PR-based update approach instead.
5. Confirm the run succeeds. The first successful run populates real stats, the public project catalogue, and a timestamped IST clock snapshot. It runs approximately every 30 minutes afterwards, subject to GitHub scheduling delays. The workflow generates a commit whenever the time snapshot changes. If this is too frequent, change the cron to `13 * * * *` or `13 */6 * * *`. Inactive public repositories may have scheduled workflows disabled after 60 days; manually re-enable if necessary.
6. Enable **Settings → Pages → Build and deployment → Deploy from a branch**, choose the default branch and `/docs`, then Save. Once deployed, the dock's clock link opens the genuine second-by-second Bengaluru clock. If Pages is not enabled, that link will not work; the README itself still renders. To preview the clock locally, open `docs/index.html` in a browser.

The README uses local SVG assets, a static fallback if its subtle CSS animation is unsupported, and GitHub's picture element for theme-aware images. It cannot execute JS or render a genuine continuously ticking time-of-day clock. The header shows the time of the last successful sync, not the current time; image caching can further delay refreshes. The separate clock uses the visitor device's current time converted to Asia/Kolkata.

## Quick Git commands (inside the existing clone, after extracting)

```bash
git status
git add README.md profile-assets scripts/update_profile.py .github/workflows/profile-sync.yml docs/index.html INSTALL.md
git commit -m "Redesign profile with auto-sync and Apple-style dock"
git push
```

If you do not want the setup notes in the repository, omit `INSTALL.md` from the add command.
