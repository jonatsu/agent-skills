# Setting Up Stevedore

Stevedore packages a service and its dependencies into one deployable bundle.

## Install

```sh
curl -fsSL https://get.stevedore.example.com | sh
stevedore --version
```

## Initialize a project

In your service's folder:

```sh
stevedore init
```

This writes `stevedore.toml`.

## Build your first bundle

```sh
stevedore build
```

Stevedore runs the build inside a container, so Docker 24 or later must be running. If `stevedore build` reports
`cannot connect to daemon`, start Docker and try again.

## Inspect the bundle

```sh
stevedore inspect dist/app.bundle | jq '.layers'
```

You need `jq` 1.7 for this step.

## Publish

Log in to your registry first. Your account needs the `publisher` role, which an administrator grants.

```sh
stevedore publish dist/app.bundle
```
