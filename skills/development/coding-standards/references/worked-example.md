# Grown code and the same code well divided

A library lends tools and collects late fees. The example is invented. Copy the way of dividing, not the subject or the
language. Imports and docstrings are left out.

The task is a refactoring: the structure changes, and the behavior stays.

## The grown version

```python
def process(path, flag):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if flag:
        for d in data:
            if not d["returned"]:
                n = (date.today() - date.fromisoformat(d["due"])).days
                if n > 0:
                    text = f"Dear {d['member']}, please pay {min(n * 50, 1000)} cents.\n"
                    Path("letters", f"{d['loan_id']}.txt").write_text(text, encoding="utf-8")
    else:
        total = 0
        for d in data:
            if not d["returned"]:
                n = (date.today() - date.fromisoformat(d["due"])).days
                if n > 0:
                    total += min(n * 50, 1000)
        print(f"Open fees: {total} cents")
```

What makes it hard to change:

- The fee rule stands in two places, so a new price needs two edits.
- `flag` switches between two different jobs, and `process`, `d`, and `n` say nothing about them.
- Nobody can test the fee without a file and today's date.

## The well divided version

```python
FEE_PER_DAY_CENTS = 50
MAX_FEE_CENTS = 1000


def late_fee_cents(loan: dict, today: date) -> int:
    if loan["returned"]:
        return 0
    days_late = max((today - date.fromisoformat(loan["due"])).days, 0)
    return min(days_late * FEE_PER_DAY_CENTS, MAX_FEE_CENTS)


def total_late_fees_cents(loans: list[dict], today: date) -> int:
    return sum(late_fee_cents(loan, today) for loan in loans)


def write_fee_letters(loans: list[dict], folder: Path, today: date) -> None:
    for loan in loans:
        fee = late_fee_cents(loan, today)
        if fee > 0:
            text = f"Dear {loan['member']}, please pay {fee} cents.\n"
            (folder / f"{loan['loan_id']}.txt").write_text(text, encoding="utf-8")


# The old entry point stays, because code outside this repository may call it.
def process(path, flag):
    loans = json.loads(Path(path).read_text(encoding="utf-8"))
    today = date.today()
    if flag:
        write_fee_letters(loans, Path("letters"), today)
    else:
        print(f"Open fees: {total_late_fees_cents(loans, today)} cents")
```

The fee rule stands in one place. Two functions calculate without a file, a clock, or a `print`, so a test can call them
with plain values. Only `process` reads the file, asks for the date, and prints.

## What stayed, and what was left out on purpose

- **`process` stays,** because it is a public name. If it were private, with all its callers in the project, the callers
  would call the new functions, and `process` would go.
- **No comment gives a reason for the maximum fee,** because neither the code nor its history shows one. The value has
  a name, and the reply says that the reason is unknown.
- **No type for a loan yet,** because it would change behavior. The next section shows it.
- **No interface for the letters,** because there is one kind of letter and no outside service.
- **No class for the fee,** because one function without state is enough.
- **No setting for the price,** because only one price is in use. The named constant is the one place to change it.
- **No second file,** because the code is short and has one subject. If another feature needs the fee, `late_fee_cents`
  and its constants move into a module `late_fees` that both can import.

## The next change, kept apart

Several functions pass the same values around, and a wrong entry stops the letters halfway. A type that is filled where
the file is read solves both. It refuses entries that worked before, so propose it to the user, and do not mix it into
the refactoring:

```python
@dataclass(frozen=True)
class OpenLoan:
    loan_id: str
    member: str
    due: date


def read_open_loans(path: Path) -> list[OpenLoan]:
    entries = json.loads(path.read_text(encoding="utf-8"))
    loans = []
    for number, entry in enumerate(entries, start=1):
        try:
            if not entry["returned"]:
                loans.append(OpenLoan(entry["loan_id"], entry["member"], date.fromisoformat(entry["due"])))
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"{path}, entry {number}: missing or wrong value ({error!r})") from error
    return loans
```

The other functions then take an `OpenLoan`, and `late_fee_cents` no longer asks whether the loan is returned. This
reader checks that the fields are there and that the date is valid. A schema could also check the other values.

## Compare the behavior case by case

| Entry | Grown and divided version | After the next change |
| -- | -- | -- |
| Open, 3 days late | 150 cents, and a letter | The same |
| Open, due today | No fee, and no letter | The same |
| Open, 100 days late | 1000 cents, and a letter | The same |
| Returned, without a date | Skipped | The same |
| Open, without a date | Both jobs stop with a `KeyError`. Letters for earlier entries are already written | Both jobs stop with a message that names the entry, before the first letter |
| Open and late, without a member | Counts in the total. The letters stop at this entry | Both jobs stop, as in the row above |

## What to tell the user

Both jobs give the same results as before, and `process` still works. One small effect differs: the program now asks for
the date once, so all loans of one run are judged by the same day, even if the run passes midnight. The reason for the
maximum of 1000 cents is unknown. As a separate change, propose the type `OpenLoan`, and name the entries that it would
refuse.
