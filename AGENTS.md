# Public publishing project

The intended destination is the existing **public** GitHub repository
`wxyz-claw/clawd-pages`. Verify the remote and current visibility before a push.
Stop on a destination or audience change. These instructions grant no access.

- Reusable publishing source, approved public articles and public attribution
  are intended. Keep personal information out of files, commit messages and PRs.
  Exclude local identities and paths, private reading activity, private messages,
  account details, credentials, personalized notes and selection signals.
- The authorized [X Digest workflow](x-digest/JOB.md) handles editions. Its
  output set is separate from source maintenance. Review generated JSON as
  carefully as HTML before staging. Keep captures, debug logs, caches and
  temporary files outside the public checkout. Never stage a whole working tree.
- Preserve published links and historical editions. Daily Briefing publication
  has moved away. Do not revive it, start a schedule, dispatch a deployment,
  change hosting or run live generators as a maintenance check. The Reading
  Stack importer is limited to offline previews. Public maintenance publication
  needs explicit approval. Keep the existing review process.

Maintenance covers source reliability, tests and sanitized archive documentation.
Use synthetic local fixtures and temporary output paths. Do not invoke bird,
summary providers or live sources. Run `python3 -m unittest discover -s tests -v`
and `node tests/test_cache_ownership.cjs`. Tests do not establish hosted behavior.
See [review ledger](docs/reviews/2026-10-15.md) for coverage and rollback boundaries.

Read-only provider checks on 2026-10-15 confirmed active GitHub Pages legacy
publishing from main. The user authorized preservation on the separate
`review/six-area-20261015` branch after checking branch triggers. The user then
explicitly approved merging/pushing its reviewed maintenance candidate
`acadee9e4be232d59e9b447e1effb86a7730b098` to the existing public website on
2026-10-15. This permits that bounded maintenance publication through the normal
main/Pages path, including sanitized release evidence. It does not permit new
briefing editions, private content, configuration/access changes, a separate
Worker deployment or restarted schedules. Future publication requires its own
applicable authorization.
See [publication evidence](docs/reviews/2026-10-15-publication.md).
