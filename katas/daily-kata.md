# Daily Engineering Kata — 2027-01-01

> Refreshed: `2027-01-01 16:47 IST` (`2027-01-01 11:17 UTC`)

## SQL — Window Functions Over Self-Joins

**Key Principle:** Replace correlated subqueries or self-joins with `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` for single-pass ranking.

```
SELECT * FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at DESC) rn FROM events) t WHERE rn = 1;
```
