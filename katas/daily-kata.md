# Daily Engineering Kata — 2027-01-02

> Refreshed: `2027-01-02 14:24 IST` (`2027-01-02 08:54 UTC`)

## React — Derived State Without useEffect

**Key Principle:** Compute filtered lists and totals directly during render (or `useMemo` when expensive) instead of syncing extra state via `useEffect`.

```
const visible = useMemo(() => items.filter(x => x.active), [items]);
```
