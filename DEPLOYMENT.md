# Deploying Sigma Tax

Sigma Tax uses Telegram long polling. It must run as exactly one continuously running worker process.

## Required environment variables

- `BOT_TOKEN`: Telegram bot token. Add it only in the hosting provider's protected environment-variable or secret settings.
- `DATABASE_PATH`: optional; defaults to `data/sigma_tax.db`. For a container, set it to `/app/data/sigma_tax.db` and attach persistent storage at `/app/data`.

Never commit `.env`, paste the token into chat, or put it in a Docker image.

## Container

The repository includes a Dockerfile. Build and run it with a persistent volume mounted at `/app/data` and set `BOT_TOKEN` in the runtime environment.

## Before starting the worker

1. Confirm the token belongs to the intended Telegram bot.
2. Stop any previous instance using the same token.
3. Remove any webhook if the previous setup used webhooks; long polling and an active webhook cannot be used together.
4. Start exactly one worker instance.
5. Open the bot in Telegram and send `/start`; verify the reply keyboard and test «🏠 Главное меню» and «❓ Помощь».

## Important

GitHub Actions only runs tests; it is not a permanent bot host. A successful test workflow does not mean the Telegram bot is online.

Choose a hosting provider that supports a continuously running background worker and persistent disk/storage. Check current free-tier, regional, and payment requirements before selecting it. Some free services sleep or do not offer always-on workers, which would make the bot appear offline.

If the bot is already running elsewhere, do not start a second polling worker with the same token. First identify and stop or migrate the existing instance.
