# Snippet Spotlight — 2027-01-01

> Selected: `typescript/typed_result.ts` • Updated `2027-01-01 18:47 IST` (`2027-01-01 13:17 UTC`)

```ts
/**
 * Exhaustive Result union for predictable TypeScript service error handling.
 */
export type Result<T, E = Error> =
  | { ok: true; value: T }
  | { ok: false; error: E };

export const ok = <T>(value: T): Result<T, never> => ({ ok: true, value });

export const err = <E>(error: E): Result<never, E> => ({ ok: false, error });

export async function tryCatch<T>(fn: () => Promise<T>): Promise<Result<T, Error>> {
  try {
    return ok(await fn());
  } catch (error) {
    return err(error instanceof Error ? error : new Error(String(error)));
  }
}
```
