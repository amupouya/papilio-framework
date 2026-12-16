---
paths:
  - "src/**/domain/**/*.py"
  - "src/**/models/**/*.py"
  - "src/**/postgres/**/*.py"
  - "src/**/repositories/**/*.py"
  - "src/**/redis.py"
  - "src/**/cache.py"
  - "src/**/graph.py"
  - "src/**/vector.py"
  - "migrations/**/*.py"
---
Read `docs/engineering/papilio/python-web/data.md` and
`docs/engineering/papilio/guides/data.md` from the project root.
Keep queries in the owning feature and check transaction lifetime before
adding cache invalidation or publishing an event.
