# Production Failure Labs

[Tiếng Việt](README.md)

Run six failures and compare before and after the fix.

Open a terminal here. Use Python 3.10+ or Docker Compose. No services required. Numbers are local fixture results, not benchmarks.

```sh
python -X utf8 labs.py all --lang en
# or
docker compose run --rm labs all --lang en
```

Rows show before and after. An unexpected result fails the run. Replace all with one lab name to run it in isolation.

## pool · An SQL error empties the pool

`python -X utf8 labs.py pool --lang en`

One failed query leaks the only connection. Returning it in finally restores the idle count from 0 to 1. A real pool must also roll back failed transactions.

[Try the related exercise](https://techcraft-official.github.io/awesome-engineering/repo/developer-roadmap/en/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)

## stampede · Eight readers, one key

`python -X utf8 labs.py stampede --lang en`

Eight threads meet on a cache miss. Rechecking inside the lock reduces simulated origin reads from 8 to 1. Would a process-local lock still work across two processes?

[Try the related exercise](https://techcraft-official.github.io/awesome-engineering/repo/awesome-redis/en/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)

## payment · Lost reply after commit

`python -X utf8 labs.py payment --lang en`

Replay the same order. The SQLite ledger falls from 200 to the intended 100 when receipt and debit commit together. Reusing the key with another amount must fail. An external processor needs separate reconciliation.

[Try the related exercise](https://techcraft-official.github.io/awesome-engineering/repo/system-design-101/en/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)
[Payment System Design · From Checkout to Reconciliation (English)](https://dub.sh/payment-udemy-en)

## deadlock · Opposing lock order

`python -X utf8 labs.py deadlock --lang en`

Two threads hold opposite locks. A nonblocking second acquisition exposes two potential wait edges without hanging. A shared lock order lets both finish with zero circular edges.

[Try the related exercise](https://techcraft-official.github.io/awesome-engineering/repo/eng-practices/en/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)

## retry · Retries at three layers

`python -X utf8 labs.py retry --lang en`

Each layer attempts three calls in this all-timeout model. Letting one layer own retries cuts origin attempts from 27 to 3. Check the deadline budget separately.

[Try the related exercise](https://techcraft-official.github.io/awesome-engineering/repo/public-apis/en/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)

## replica · A stale profile read

`python -X utf8 labs.py replica --lang en`

A SQLite snapshot stays at version 1 after a write to version 2. Compare against the session minimum and fall back to the primary. A second backup simulates catch-up.

[Try the related exercise](https://techcraft-official.github.io/awesome-engineering/repo/talent-plan/en/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)

---

[Suggest a reproducible example](https://github.com/techcraft-official/production-incident-handbook/issues/new) · [Star the repository to save it](https://github.com/techcraft-official/production-incident-handbook)
