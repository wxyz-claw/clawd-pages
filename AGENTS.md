# Historical public archive

Every tracked file and commit to this origin is public. Do not add personalized
briefings, private records, private-site identifiers or credentials. Preserve
existing editions.

The daily briefing publishing responsibility has retired from this repository.
Do not dispatch Pages/Worker deployment without explicit maintenance-publication
approval, revive scheduled jobs, run digest
generators or use the reading importer to write/push new content. Existing HTML
and configuration are retained for provenance, not deployment instructions.

Maintenance covers source reliability, tests and sanitized archive documentation.
Use synthetic local fixtures and temporary output paths. Do not invoke bird,
summary providers or live sources. Run `node tests/test_cache_ownership.cjs`. The current suite contains no Python tests.
Treat `python3 -m unittest discover -s tests -v` as an inventory check while discovery
finds zero cases. Restore the Python gate when a suite returns. Tests do not establish hosted behavior.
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

## When to record a decision

When deciding a lasting change to the public build, upload boundary or workflow activation, write a short ADR beside the affected project guide using the [decision template](#adr-template). Include cross-service contracts, recurring failures that lead to lasting restrictions, and changes to release gates, safeguards or rollback policy. Routine fixes and minor refactors need no ADR.

### ADR template

Record date and owner, original hazard and evidence links, assumptions, scope, alternatives and tradeoffs. Which public artifact can change, and how will a dry run detect private material or an unintended publication? State the choice, regression check, rollback and revisit or expiry trigger. If a release stalls, consult the originating ADR and recheck the risk. Link a superseding decision both ways and preserve the original.

## Repository destination

For already authorized branch or PR work, use the public repository `wxyz-claw/clawd-pages`. Before pushing, verify the effective push URL and current GitHub visibility. Stop if either cannot be verified or the destination or audience changes. This grants no permission and leaves existing review and publication rules in force.

## Guard improvements against regressions

For a material change to behavior, reliability, performance, architecture or
security, state what must remain true in the existing change record. Link and run
a test or guard that catches a regression, or add the smallest effective one. When
feasible, show it failing on the old version or a deliberately regressed fixture,
then passing on the candidate. For example, dry-run a fabricated archive and check
that an extra non-public file stays out of the upload.

For performance, check results and count work on fixed inputs. Confirm gains with
a calibrated benchmark or an authorized live metric. Avoid flaky time limits. If
automation is impractical, record why, the alternative evidence or signal and when
to revisit it. Keep required checks. Skip duplicate tests and new tests for
trivial prose or configuration edits.
