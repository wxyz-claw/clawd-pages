# Clawd Pages

Clawd Pages is deliberately public. The reusable publishing code, approved
articles and public source attribution belong here. The [X Digest](x-digest/JOB.md)
publishes curated editions. The [Reading Stack](reading/README.md), historical
editions and web utilities retain their existing links. Daily Briefing moved
elsewhere. Its archive is frozen.

Public source and website assets have different roles. Keep reusable programs
under review in Git. Publish only finished pages and their required assets.
Keep personal information out of both, including local usernames and paths,
private reading or messaging history, account state and credentials. Public
posts and author credits may be included without disclosing who read, saved
or selected them. See the [publication rules](AGENTS.md).

GitHub Pages currently serves the root of `main`. A file committed there may
be downloadable even without a link. Changes to the site, its publishing jobs
or hosting still require the applicable approval. The retained
`wrangler.jsonc` describes a former Worker deployment. There is no checked-in
GitHub Actions workflow.

## Offline maintenance

The reading importer permits only an offline preview using an explicit local
thread fixture and no live summary provider:

```sh
python3 reading/ingest.py --dry-run --thread-file /tmp/synthetic-thread.txt --no-summary
python3 -m unittest discover -s tests -v
node tests/test_cache_ownership.cjs
```

These source checks do not modify editions or publish anything. Historical
generators and templates remain for provenance; do not run them against the
archive. External schedules, hosting and authentication are not proven by source
review.

## Historical maintenance

The [October review](docs/reviews/2026-10-15.md) and its
[publication record](docs/reviews/2026-10-15-publication.md) cover a specific
maintenance release. They grant no ongoing permission to publish or restart jobs.
