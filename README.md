# مدقق أرقام الموبايل · Egyptian phone numbers

A form asks for a phone number. Somebody types eleven digits, the form says
"thank you", and the confirmation SMS never arrives. The number was the wrong
length, or it started with a prefix that belongs to a landline, or it was a
number that cannot receive messages at all. Nothing in the form knew the
difference between eleven digits and a phone.

**The idea:** a phone number is not a string of digits, it is a structure — a
country code, an operator or area prefix, and a subscriber number of a known
length — so it can be checked against the published plan and answered with the
reason. The same check is what a signup form, a mailing list import and a
delivery app all need before they promise to send anything.

**Live page:** https://hamza44ahmed55.github.io/22-egypt-phone-validator/

## What it does

```bash
# one number
python3 run_phone_check.py check 01012345678

# a column of them, with the reason for every line that fails
python3 run_phone_check.py bulk examples/numbers-synthetic.csv --csv-out report.csv

# the numbering plan it checks against, and where it came from
python3 run_phone_check.py plan
```

The answer is a reason, not a verdict:

```
0101234567 is not a number that can receive a message.
  a mobile number has 11 digits: 0, the operator prefix, then eight digits; this has 10

1012345678 is not a number that can receive a message.
  a mobile number starts with 0 and has 11 digits; this looks like one without the 0
  did you mean 01012345678?
```

Exit codes: `0` every number is one that can receive a message, `1` at least one
is not, `2` the file could not be read.

## What it accepts, and what it refuses

- **Spaces, dashes, brackets, `+20`, `0020`, a bare `20`, and Arabic-Indic or
  Persian digits** are all the same number, and all of them come out as
  `01012345678`.
- **A missing leading zero is corrected when there is exactly one fix.** A
  missing digit anywhere is not corrected, because a guessed correction sends an
  SMS to a stranger.
- **A number that is a real service number is named**: 122 is the police, 123 the
  ambulance, 180 the fire brigade, and ten more. They are not contact numbers and
  the check says so instead of calling them invalid.
- **Length and prefix decide together.** Ten digits is a whole Cairo landline
  (`0223456789`) and a mobile with a digit missing (`0101234567`), so the check
  reads the prefix before it counts. Prefixes move as well: 10th of Ramadan City
  was on 015 and moved to 055 in 2017, so 015 is a mobile prefix only and a
  ten-digit number starting 015 is refused as a mobile one digit short.
- **A file is read, never guessed at.** A missing column is named, a row with more
  cells than the header is refused with its line number, and text that came out of
  the file is written into the report with a leading apostrophe when it starts
  with `=`, `+`, `-` or `@`, so a spreadsheet cannot run it as a formula.

## The plan is data with a source

The mobile prefixes (010 Vodafone, 011 Etisalat, 012 Orange, 015 We), the 26 area
codes and the service numbers are in `phonecheck/plan.py` with the source and the
date they were read: the Wikipedia article on telephone numbers in Egypt, which
cites the regulator, the National Telecommunications Regulatory Authority, read
on 2026-12-30. Where the regulator's own filing says something different from
that article, the filing wins and is cited next to the entry: the NTRA
communication of 10.IX.2017 to the ITU moved 10th of Ramadan City from the area
code 15 to 55, so 015 is not a landline prefix here. `run_phone_check.py plan`
prints the whole plan with both sources, so the list can be argued with instead
of trusted.

The first published version of this list read that city's number out of the
Wikipedia table as a three-digit code, which made every real number there one
digit too long: 0554123456 was refused and 05541234567 was accepted. It was
corrected on 2026-12-30, test first, and `.reviews/red-run-2026-12-30.txt` is the
run that showed it.

## What the tests bought, since this is the test-driven project

The tests were written first. `tests/test_validate.py` was written against the
behaviour I wanted and run before `phonecheck/` existed: twenty-one tests, all
failing on an import error. That first red run is in `.reviews/tdd-log.txt`. Then
the modules were written, and the same twenty-one tests passed without a single
test being changed.

That order is what bought three things here:

- **The API was decided by the caller, not the implementer.** Writing
  `validate("1012345678").suggested == "01012345678"` before there was a
  `validate` forced the return shape to be a result with a suggestion, not a
  boolean and not an exception.
- **The awkward cases were found before the code could hide them.** Ten digits
  being a whole Cairo landline and a mobile one digit short, and a service number
  that must not be called invalid, were both written down as failing tests before
  the first line of `validate.py`.
- **The refactor is safe to do later.** The rules live in `plan.py` and the
  answer in `validate.py`; when the plan changes, the tests say which behaviour
  moved.

The page carries its own copy of the rules so it runs without the tool, and its
checks use the same numbers as the Python tests, so the two cannot drift apart
without one of them going red.

## The tests

```bash
python3 -m unittest discover -s tests -t .     # 45 tests
node tests/test_validate_js.js                 # 19 checks on the page's own copy
```

## What this is not

It does not check whether a number is in service, who owns it, or whether it can
receive a message right now. It checks the number against the published plan,
which is the part that can be checked without sending anything.

MIT licensed.
