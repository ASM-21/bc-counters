# First run checklist

What a human checks after the first real run in GitHub Actions (CLAUDE.md A10). The first part comes from the template and applies to every repo; the second part is this repo's.

## From the template

1. CI: open the Actions tab after the first push and confirm the `ci` workflow ran `make verify` and passed. Assumed, not verified from this sandbox: that the ubuntu-latest runner image provides `make` and `node`. If `make` is missing the job fails at once; if `node` is missing, `make test` skips JavaScript tests with a note, or fails if the repo has JavaScript tests.
2. Action pins: the three action SHAs in docs/MAINTAINING.md were checked with `git ls-remote` on 2026-10-19. Confirm each step in the first run log shows the same commit. No line is marked `# SHA UNVERIFIED`.
3. Keepalive: run the `keepalive` workflow once by hand (Actions tab, "Run workflow", default branch). On an active repo it should print "keepalive: not needed" and make no commit.
4. Keepalive assumption, unverified: the GitHub docs read on 2026-10-19 say scheduled workflows are disabled after 60 days without "repository activity", but do not say whether a push made with the workflow's GITHUB_TOKEN counts. Once the repo has been quiet for about 50 days, check in the Actions tab that a keepalive commit appeared and that scheduled workflows are still enabled. If they were disabled, re-enable them by hand and record it in docs/DECISIONS.md.
5. Keepalive push permission: the first time the keepalive commits, confirm the push succeeded. If branch protection blocks the bot, allow it or switch the job to open a pull request instead.
6. Issue forms: confirm "Report a wrong value" appears under New issue and blank issues are offered only to maintainers. Create the label `wrong-value` in the repo, since an issue form does not create missing labels.
7. Failure issues: the first time a pipeline gate fails, confirm exactly one issue was opened for its failure key, and that a second failure updated that issue instead of opening another.
8. Social preview: upload `.github/social-preview.png` in the repo settings and check it in a link preview.

## This repo

1. CI and node: the parity test (`tests/test_parity.py`) needs `node` and fails in CI without it. Confirm the `ci` run log shows it passed, not skipped. If ubuntu-latest has no node, add actions/setup-node with a verified SHA.
2. CI and the vendored bc-calc wheel: confirm `uv sync` installed `bc-calc 0.1.0` from `vendor/bc-calc/` (the log line names the file). After bc-calc is public, switch the source to its git tag (docs/LAUNCH_CHECKLIST.md) and confirm the lock still resolves.
3. Refresh: run the `refresh` workflow by hand. With no published bc-dataset release it should print "bc-dataset has no published release yet; nothing to do" and make no commit. The LATEST.json URL in `tools/refresh.py` (`https://raw.githubusercontent.com/ASM-21/bc-dataset/main/LATEST.json`) is UNVERIFIED: once bc-dataset is public, open it in a browser; if it is elsewhere, fix `LATEST_URL` and the line in docs/DECISIONS.md D-43.
4. First refresh with a published release: the run should commit new site/data files as github-actions[bot]. Compare `site/data/PROVENANCE.json` (tag, sha256) with bc-dataset's release page, and the stage and form counts with the region table in the README. If a gate fails, exactly one issue per failure key should open (`refresh:...`), and site/data should not change.
5. Pages: enable GitHub Pages with "GitHub Actions" as the source, run `pages` by hand, open the site on a phone, search "Rich Cat", press "Suggest lineups", and check that the result matches the README example.
6. The `pipeline-failure` label: create it in the repo, since the refresh failure step uses it.
