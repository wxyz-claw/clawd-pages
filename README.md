# Clawd Pages — historical public archive

This repository preserves public digests, reports, reading pages and small web
utilities. Existing editions remain historical evidence. The daily briefing
publishing responsibility has moved away from this repository; this checkout
must not receive new personalized content or private records.

Start with [archive maintenance instructions](AGENTS.md) and the
[review ledger](docs/reviews/2026-10-15.md). The retained `wrangler.jsonc` describes
a former static Worker deployment. It is historical configuration, not an
instruction to deploy. Public maintenance publication requires explicit approval;
do not restart old jobs.
There is no checked-in GitHub Actions workflow.

Use Python 3.12 or newer for the reading importer. Prepare a local
synthetic text file with a title and body. Only offline preview is supported.

```sh
python3 reading/ingest.py --dry-run --thread-file /tmp/synthetic-thread.txt --no-summary
node tests/test_cache_ownership.cjs
```

The October review recorded Python tests, but the current `tests/` tree
contains only the [cache test](tests/test_cache_ownership.cjs). Treat
`python3 -m unittest discover -s tests -v` as an inventory check.
Zero discovered tests give no coverage, regardless of exit status.
Check the preview with a synthetic local input. The [argument guard](reading/ingest.py)
rejects invocations without `--dry-run`.
Never use a real feed or dispatch a publication for this check.

These source checks do not modify editions or publish anything. Historical
generators and templates remain for provenance; do not run them against the
archive. External schedules, hosting and authentication are not proven by source
review.

Read-only follow-up confirmed that **GitHub Pages still publishes from `main`**.
The user explicitly approved the reviewed October 15 maintenance publication
through that existing main/Pages path. This applies only to the cache-ownership
and retired-importer safeguards, synthetic tests and sanitized documentation;
archive editions and digest payloads stay unchanged. It does not revive briefing
publication or authorize private content, hosting changes or schedules. See the
[provider evidence and limits](docs/reviews/2026-10-15-publication.md).
