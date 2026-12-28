# Domain Model

The application code has these classes. Only the members listed here matter for documentation.

## Customers and Orders

`Customer` has a `name` and an `email`, and the method `placeOrder()`. A customer holds references to its orders: the
customer knows its orders, but an order does not know its customer. One customer holds zero or more orders, and each
order is held by exactly one customer.

`Order` has a `number` and a `status`, and the method `total()`. It also has the method `nextNumber()` that belongs to
the class itself rather than to an instance, and returns the next free order number.

`OrderLine` has a `quantity` and a `unitPrice`. A line is part of its order and is deleted with it. An order has one or
more lines, and each line belongs to exactly one order.

## Payments

`Payment` is an abstract class with an `amount`. Its method `authorize(amount)` has no body of its own, and every
payment type must implement it. Its method `refund()` is concrete.

`CardPayment` and `BankTransfer` are the two payment types, and each is a kind of `Payment`.

`PaymentGateway` is the client of the external card processor. A `CardPayment` calls it while authorizing, but does
not keep a reference to it afterwards.

## Catalogue

`Product` has a `sku` and a `price`. `Category` has a `name`. The code records only that a product and a category are
related: the relation has no direction, no ownership, and no multiplicity.
