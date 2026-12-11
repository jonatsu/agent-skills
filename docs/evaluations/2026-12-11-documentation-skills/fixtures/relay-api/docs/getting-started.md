# Getting Started with Relay

Relay sends transactional email through a REST API. This guide takes about five minutes.

## Step 1: Install the client

```sh
npm install @relay/client
```

## Step 2: Create a project

Sign in to the Relay dashboard and click **New project**. Name it anything you like.

## Step 3: Create an API key

Open **Settings > API keys** and click **Create key**. Copy the key into your environment:

```sh
export RELAY_KEY=<your key>
```

## Step 4: Verify your sending domain

Add the DNS records shown under **Domains** and wait for the status to turn green.

## Step 5: Send your first email

```js
const relay = new Relay(process.env.RELAY_KEY);
await relay.send({ from: "you@example.com", to: "test@example.com", subject: "Hello", text: "It works" });
```

You should see the message in the recipient's inbox.

## Next steps

- [Templates](templates.md)
- [Webhooks](webhooks.md)
