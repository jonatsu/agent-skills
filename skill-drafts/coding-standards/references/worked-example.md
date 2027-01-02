# Grown code and the same code well divided

A library lends tools and collects late fees. The example is invented. Copy the way of dividing, not the subject or the
language. Imports and docstrings are left out.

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
MAX_FEE_CENTS = 1000  # Above this, members kept the tool instead of bringing it back.


@dataclass(frozen=True)
class Loan:
    loan_id: str
    member: str
    due: date
    is_returned: bool


def late_fee_cents(loan: Loan, today: date) -> int:
    if loan.is_returned:
        return 0
    days_late = max((today - loan.due).days, 0)
    return min(days_late * FEE_PER_DAY_CENTS, MAX_FEE_CENTS)


def read_loans(path: Path) -> list[Loan]:
    entries = json.loads(path.read_text(encoding="utf-8"))
    return [
        Loan(entry["loan_id"], entry["member"], date.fromisoformat(entry["due"]), entry["returned"])
        for entry in entries
    ]


def write_fee_letters(loans: Iterable[Loan], folder: Path, today: date) -> None:
    for loan in loans:
        fee = late_fee_cents(loan, today)
        if fee > 0:
            text = f"Dear {loan.member}, please pay {fee} cents.\n"
            (folder / f"{loan.loan_id}.txt").write_text(text, encoding="utf-8")


def print_open_fees(loans: Iterable[Loan], today: date) -> None:
    total = sum(late_fee_cents(loan, today) for loan in loans)
    print(f"Open fees: {total} cents")
```

The callers change with it:

| Old call | New call |
| -- | -- |
| `process(path, True)` | `write_fee_letters(read_loans(Path(path)), Path("letters"), date.today())` |
| `process(path, False)` | `print_open_fees(read_loans(Path(path)), date.today())` |

## What was left out on purpose

- **No interface for the letters,** because there is one kind of letter and no outside service.
- **No class for the fee,** because one function without state is enough.
- **No setting for the price,** because only one price is in use. The named constant is the one place to change it.
- **No second file,** because the code is short and has one subject. If another feature needs the fee, `Loan` and
  `late_fee_cents` move into a module `late_fees` that both can import.

## What to tell the user

If all entries are complete, both versions write the same letters and print the same total. One effect differs: an entry
with a missing field now always stops the program before the first letter. The old version could stop halfway, or not
notice the missing field. Checks with clear messages for such entries would be new behavior, so they belong in a
separate change.
