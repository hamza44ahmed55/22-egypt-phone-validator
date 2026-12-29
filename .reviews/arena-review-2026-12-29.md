# Arena second opinion, 2026-12-29

Model name requested: `arena-auto`. Key written with `tools vault write-file` at
the start and deleted at the end.

## Calls

1. Probe, `max_tokens 16`: 200, cost 0.000076 USD.
2. Review, four modules and the test file, `max_tokens 12000`: 200 in 43.8s,
   `finish_reason: length`, 12,000 completion tokens, **0 characters of answer**,
   all of them spent in the reasoning channel. Cost 0.007842.
3. One retry with a much smaller payload (two modules, a shorter question),
   `max_tokens 12000`: 200 in 59.4s, the same result — `finish_reason: length`,
   12,000 tokens, 0 characters of content. Cost 0.0074601.

Total 0.0153781 USD. No usable second opinion.

## What that means for this project

The local pass is the only pass today, and the report says so. Two attempts were
worth making; a third would have been the same request to the same endpoint and
would only have spent more of the budget.

## What the local pass found instead

Two real bugs, both found by typing awkward numbers into the tool rather than by
reading it:

1. **A landline with the country code was refused.** `+20 3 456 7890` is an
   Alexandria number, and the normaliser only stripped the `20` when what was left
   was longer than ten digits, which is true for a Cairo number and a mobile and
   false for Alexandria. The guard is `>= 10` now, and both `+20 3 456 7890` and
   `20 3 456 7890` come out as `034567890`.
2. **The reason for a number with letters in it was scrambled.** The offending
   characters were sorted and de-duplicated, so `01012345678 ext 5` reported
   `'etx'` — a string that appears nowhere in what the person typed. They are now
   reported in the order they were typed: `'ext'`.

Both have tests, in the Python suite and in the page's copy.
