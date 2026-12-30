# Sigma Tax — Project Memory

Last updated: 2026-12-30

This file is the current project brief and source of truth for Sigma Tax development. Distinguish implemented code from live deployment and verified external integrations.

## 1. Product vision

Sigma Tax is a Telegram-first personal assistant inspired by Jarvis. The user wants maximum assistant-led implementation, minimal manual setup, simple phone-friendly instructions, and free or low-cost tools wherever practical.

## 2. Repository and branches

- Repository: `lev6752/Sigma-Tax`
- Default branch: `main`
- Last checked visibility: public. Do not commit secrets or personal data. Recommend making the repository private before storing any sensitive project material.
- Branch inspection on 2026-12-30 found only `main`; no parallel branches were returned.
- GitHub is the code workspace. A commit does not deploy or start the Telegram bot.

## 3. Telegram status

- Existing Telegram bot handle recorded in the original Notion passport: `@Taksapomoshnik1bot`. Treat this as the expected bot identity, not proof of a live connection.
- Python entry point: `main.py`; framework: aiogram 3; update mode: long polling.
- Configuration reads `BOT_TOKEN` and `DATABASE_PATH` from environment variables / local `.env`.
- `/start` displays the reply keyboard in `app/keyboards.py`.
- The keyboard includes tasks, wishes, purchases, finance, income, expenses, deposits, analytics, study, leisure, home and help.
- Handlers and data layer exist in the repository. Real Telegram connection, token validity, running host, and end-to-end message exchange have not been verified.
- ChatGPT has no direct access to the bot's Telegram chats or BotFather settings. Never ask the user to paste a bot token into chat or commit it to Git.
- Before enabling another polling process, check that no other service is polling the same bot or holding its webhook.

## 4. Implemented code (repository inspection)

- `main.py`: initializes SQLite and starts aiogram polling.
- `app/handlers.py`: /start and /help, menu handlers, natural-language commands, finance confirmation callbacks, purchase/task/grade/wish/deposit handling, and keyword intent fallback.
- `app/keyboards.py`: persistent reply keyboard.
- `app/db.py`: SQLite data layer for finance, grades, tasks, wishes, deposits, pending finance confirmations, and purchases.
- `app/intent_router.py`: rule-based Russian keyword intent classification. It does not invoke external services or execute autonomous tools.
- `app/agents.py`: constrained specialist-agent profile registry; not unrestricted code execution.
- `app/calculations.py`: deposit interest calculations.
- `tests/`: unit tests for calculations, intent routing, pending finance, and purchases.
- `.github/workflows/tests.yml`: GitHub Actions test workflow.
- `.env.example`: placeholder configuration only; never put real credentials here.

## 5. Known CI issue at last check

- Latest inspected push workflow for commit `a0bac66312026afe427e3d227583a9918042650e` completed with failure.
- The failing test was `test_unknown_and_empty_messages`: the task intent rule matched the common phrase "как дела?" because it used the broad substring "дела".
- Fix narrowed the task keywords and added regression coverage. Confirm the next GitHub Actions run before reporting CI as green.

## 6. Main assistant and specialist agents

Build a conversational Russian-language assistant that routes requests to capabilities, maintains user-approved context, and creates new specialist configurations only from validated templates with explicit permissions. Do not execute unrestricted self-modifying code. Consequential external actions require user confirmation.

## 7. Feature roadmap

- Finance: income, expenses, refunds, transfers, categories, budgets, reports; confirmation before saving ambiguous entries.
- Deposits: register, transparent estimates, and current Russian bank-offer comparisons using official sources.
- Study: grades, averages, progress, revision and explanations.
- Tasks and wishes: lists, progress and reminders when infrastructure supports them.
- Shopping: compare price, seller, warranty, returns, delivery and review patterns.
- Leisure: film releases, trailers, cinema/theatre information and tickets in Russia.
- Travel: flights and hotels with current prices and conditions.
- Receipts: OCR with user review and correction before saving.
- AI: add a provider adapter only after core Telegram exchange is stable; free quotas may be limited.

## 8. Safety and privacy

- Never expose bot tokens, API keys, passwords, banking credentials, CVV or SMS codes.
- Keep personal records private and minimize collected data.
- Do not perform bank transfers or open financial products.
- Clearly label estimates, stale data and uncertain OCR or external search results.
- Do not claim features are connected, deployed or tested until there is evidence.

## 9. Next steps

1. Confirm the updated tests pass in GitHub Actions.
2. Finish the Telegram keyboard and test its handlers.
3. Choose a hosting/runtime path that can keep the bot polling continuously; check current free-tier limits before committing to a provider.
4. Add the bot token only in the host's protected environment-variable/secret settings.
5. Check for an existing webhook or polling process, start exactly one bot instance, and verify /start plus menu button responses in Telegram.
6. Only then add AI replies and further external integrations.
