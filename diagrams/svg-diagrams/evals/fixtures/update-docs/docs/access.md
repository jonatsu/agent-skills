# Access Rules

These are the permissions for the release and fleet tooling once next month's migration is done. Field technicians
are the only people who can open a shell on a device, and only through the break-glass account, which pages the
on-call lead when it is used.

Components, in this order: signing service, update server, bundle storage, device shell, telemetry dashboards.

Release engineers administer the signing service and the update server, can read and write bundle storage, have no
device shell access, and can read the telemetry dashboards.

Field technicians have no access to the signing service, can sign in to the update server to see rollout status,
can read bundle storage, use the device shell through the break-glass account only, and can read the telemetry
dashboards.

Support staff have no access to the signing service, bundle storage, or the device shell. They can sign in to the
update server and read the telemetry dashboards.

The build pipeline account can submit signing requests to the signing service and can read and write bundle storage.
It has no access to the device shell or the telemetry dashboards. Its update server access after the migration is
not decided yet.
