# How to repair a circular import

Two modules form a cycle when each one needs the other, directly or through further modules. Python runs the first
module only up to its import of the second one. The second module then finds a half-finished module, and the error names
a "partially initialized module".

A cycle that works is no defect by itself. Repair it if it causes a failure or concrete harm to maintenance, or if the
task asks for it. In new code, avoid the cycle from the start.

## Choose the repair

Use the first repair that fits:

1. **The import goes through the package itself.** If `mypkg/__init__.py` re-exports names from `mypkg/orders.py`, and
   `orders.py` imports from `mypkg`, import from the module that defines the name instead, such as `mypkg.prices`.
2. **Only type hints (annotations) need the import.** Move it under `if TYPE_CHECKING:`, after the check in the next section.
3. **Both modules need the same piece.** Move that piece into a module that both can import and that imports neither.
4. **One side can be replaced.** Describe what the caller needs as a `Protocol`, and pass the implementation in. The
   caller then never imports it.

## Check before you use `TYPE_CHECKING`

An import under `if TYPE_CHECKING:` does not exist while the program runs. First check whether anything reads the
annotations at runtime. If so, keep the import at runtime, and choose another repair. Common readers are:

- Typer, for the parameters of a command
- Pydantic, and frameworks that validate or inject values by annotation
- code that calls `typing.get_type_hints()`
- code that calls `inspect.signature()`. In Python 3.14, it fails with a `NameError` on a name that exists only under
  `TYPE_CHECKING`, unless the module has the `__future__` line below.

```python
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mypkg.orders import Order


def total_price(order: Order) -> int:
    """Return the total price of an order in cents."""
    return sum(line.price_cents for line in order.lines)
```

The `__future__` line is needed if the project supports Python 3.13 or older. If the oldest supported version is 3.14,
leave it out, because Python then evaluates annotations only on request, and the line is deprecated.

## When to import inside a function

An import inside a function runs when the function is called. It hides the cycle only as long as nothing calls the
function while the modules load. Do not use it as the repair of a cycle. It is fine for an optional dependency, for a
slow import that few calls need, or for an import order that the project documents.

## Check the repair

A cycle can fail in one import order and work in the other. In the project's environment, import each module of the
former cycle first, in a new process each time:

```sh
python -c "import mypkg.orders"
python -c "import mypkg.prices"
```

If `mypkg/__init__.py` imports one of these modules, such as `orders`, both commands start with that module, and the
second order is never tried. Then also read the imports that are left, and check that they no longer form a cycle.

If you moved an import into a function, also call that function. Then run the project's tests.

## Sources

- [`typing.TYPE_CHECKING`](https://docs.python.org/3/library/typing.html#typing.TYPE_CHECKING)
- [Changes to annotations in Python 3.14](https://docs.python.org/3/whatsnew/3.14.html)
- [Python FAQ on modules that import each other](https://docs.python.org/3/faq/programming.html)
