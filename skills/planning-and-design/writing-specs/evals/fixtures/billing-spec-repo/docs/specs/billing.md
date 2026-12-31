# Team Billing Spec

Status: accepted, revision 1. Owner: the finance lead.

Team Billing charges a team's card each month for its seats and shows admins what they pay for.

## Requirements

- **BILL-1 (Must).** On the first day of each month, the service shall charge the team's card for the number of
  seats in use at the end of the previous month.
- **BILL-2 (Must).** When a charge succeeds, the service shall email the team's billing admins an invoice listing
  each seat and its price.
- **BILL-3 (Must).** When a charge fails, the service shall email the team's billing admins with the reason and a
  link to update the card.
- **BILL-4 (Should).** When a charge fails, the service shall retry it after 3 days.
- **BILL-5 (Should).** When a charge fails three times, the service shall make the team read-only until a charge
  succeeds.
- **BILL-6 (Must).** When a charge fails, the service shall notify the billing admins by email.
- **BILL-7 (Should).** A billing admin can download every past invoice from the billing page.
- **BILL-8 (Should).** A billing admin can download last month's invoice from the billing page.
- **BILL-9 (Should).** A billing admin can download the current month's invoice from the billing page.
- **BILL-10 (Must).** Only billing admins can see invoices or change the card.

## Acceptance

- A team with 12 seats at the end of March is charged for 12 seats on 1 April, and its admins receive an invoice
  listing 12 seats.
- A declined card produces an email to the admins with the decline reason and an update link, a retry after 3 days,
  and read-only mode after the third failure.
- A member who is not a billing admin gets no invoice link and cannot open the billing page.
