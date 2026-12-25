# Deployment

The documentation site renders Mermaid 11.6. It registers the Iconify `logos` icon pack and no other pack.

## Network layout

Guests reach the service over the internet. The service runs in two network zones.

The public zone holds one load balancer, which receives the traffic from the internet and sends it to the API servers.

The private zone holds two API servers, a PostgreSQL database, a Redis cache, and a disk volume that stores uploaded
photos. Both API servers talk to the database, the cache, and the disk volume. Nothing in the private zone talks to the
internet directly.
