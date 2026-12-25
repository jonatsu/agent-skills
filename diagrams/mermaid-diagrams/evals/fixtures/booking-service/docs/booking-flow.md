# Booking Flow

One booking involves four parties: the guest, the Booking API, the Payment Provider, and the Notification Service.

1. The guest sends a booking request to the Booking API. The API is busy from receiving the request until it sends its
   reply to the guest.
2. The API asks the Payment Provider to charge the guest's card. The provider is busy from receiving the request until
   it replies with the result.
3. If the charge is approved, the API saves the booking and tries to hand a confirmation email to the Notification
   Service. The Notification Service is down, so the connection is refused and the message is lost. The API does not
   retry, and the booking still succeeds.
4. If the charge is declined, the API saves nothing and sends no email.
5. In both cases the API ends with one reply to the guest that states the result, and the guest's request is finished.
