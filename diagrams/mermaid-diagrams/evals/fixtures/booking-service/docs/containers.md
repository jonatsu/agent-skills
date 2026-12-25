# Containers

The Booking Service is made of these deployable parts.

- Web App (React, in the guest's browser): shows the booking pages.
- Booking API (Node.js): handles booking requests and holds the booking rules.
- Booking Database (PostgreSQL): stores bookings and guests.
- Event Queue (RabbitMQ): carries booking events from the API to the worker.
- Notification Worker (Python): reads booking events and sends confirmation emails.

Outside the service:

- Guest: a person who books a stay, using the Web App over HTTPS.
- Email Provider: an external system that delivers email. The Notification Worker sends mail to it over SMTP.
- Payment Provider: an external system that charges cards. The Booking API and the provider call each other over HTTPS:
  charge requests go out, and webhook callbacks come back.

Other links:

- The Web App calls the Booking API over HTTPS with JSON.
- The Booking API reads and writes the Booking Database over SQL.
- The Booking API publishes events to the Event Queue over AMQP.
- The Notification Worker consumes events from the Event Queue over AMQP.
