# Sigma Tax — Project Memory

Last updated: 2026-12-30

This file is the durable project brief and source of truth for future Sigma Tax development. Update it when requirements or implementation decisions change.

## 1. Product vision

Sigma Tax is a Telegram-first personal AI assistant inspired by Jarvis. The user wants the assistant to do as much implementation work as possible, with minimal manual setup and clear, phone-friendly instructions when user action is unavoidable.

The Telegram bot already exists and responds in Telegram. ChatGPT does not have direct access to the bot's Telegram chats or settings. GitHub is the code workspace; committing code does not deploy or run the bot by itself.

## 2. Current repository state

- Repository: `lev6752/Sigma-Tax`
- Default branch: `main`
- Last checked visibility: public. Prefer switching it to private before adding anything sensitive.
- At the last inspection, only the `main` branch was found and the repository contained a short README; no application source code was found.
- Never commit bot tokens, API keys, passwords, banking credentials, CVV, or SMS codes. Use environment variables / deployment secrets instead.
- No deployment or live Telegram integration should be claimed until it has actually been configured and tested.

## 3. Main assistant and agents

Build a main conversational agent that:
- Understands ordinary Russian-language messages and routes requests to the right capability.
- Maintains user-approved context and structured records.
- Can create new specialist-agent configurations/modules from controlled templates.
- Validates new agent definitions and restricts their tools and data access.

Do not implement unrestricted self-modifying code execution. New agents must use reviewed templates, explicit capabilities, validation, versioning, and permission boundaries. Require user confirmation for consequential external actions.

## 4. Telegram interface

Provide a practical command/menu system with buttons for:
- Мои задачи
- Мои желания
- Мои покупки
- Мои финансы
- Доходы
- Расходы
- Мои вклады
- Аналитика
- Моя учёба
- Кино и отдых

The bot should also accept natural-language messages, not force the user to navigate menus for every entry.

## 5. Personal finance

Track income, expenses, refunds, transfers between the user's own accounts, budgets, and categories.

Examples of intended interpretation:
- «Мне подарили 2000 рублей на Новый год» → income, category gift.
- «Купил продукты на 850 рублей» → expense, category groceries.
- «Положил 20 000 рублей на вклад» → transfer to own deposit, not an expense.
- «Вернули 500 рублей» → refund linked to or recorded against an earlier expense where possible.

Support reports by day, week, month, and year; category breakdowns; budget tracking; and trends.

### Receipt recognition

Allow a user to send a receipt photo. Use OCR to extract merchant, date, items, prices, total, and likely categories. Show the extracted information for confirmation and correction before saving. OCR may be imperfect; never silently treat uncertain extraction as verified data.

## 6. Deposits and savings

Maintain a register of deposits with:
- Bank, principal, currency, rate, term, opening and maturity dates.
- Capitalization, interest payout schedule, top-ups, withdrawals, and early-closure conditions.
- Expected interest and maturity amount, with assumptions shown.
- Comparison of current Russian bank offers using up-to-date sources.

Compare more than the headline rate: include amount and term eligibility, capitalization, minimum balance, top-up and withdrawal rules, early closure, offer freshness, and deposit insurance. Prefer official bank and regulator sources and show when information was checked.

Do not request or store online-banking passwords, CVV, SMS codes, or other authentication secrets. Do not execute transfers or open deposits. Any real financial action must remain under the user's control and require explicit confirmation.

## 7. Study assistant

Let the user record grades through natural-language messages. Store subject, grade, date, and optional context. Provide:
- Average grades and period summaries.
- Grade trends and subject-level progress.
- Estimates of likely final grades, clearly labeled as estimates and based on available grading rules.
- Study explanations, revision plans, and practice.

Ask for school-specific weighting rules only when needed for a reliable calculation.

## 8. Movies and leisure

For Russia, help find:
- New and upcoming films, trailers, release dates, and relevant news.
- Affordable cinema and theatre tickets.
Show location, date, price, and source freshness where available.

## 9. Travel

Help compare affordable flights and suitable hotels, including total price, baggage, cancellation conditions, location, ratings, and review patterns. Prioritize services and options available to users in Russia where relevant. Availability and prices must be checked live and clearly time-stamped.

## 10. Shopping and product research

Compare products available through Russian stores and marketplaces. Do not rank only by lowest price. Consider:
- Price and delivery cost/time.
- Review quality and recurring complaints.
- Seller reliability, warranty, returns, and product authenticity.
- Value for money and suitability for the stated need.

Clearly distinguish verified facts from review-based signals and opinions.

## 11. Tasks, wishes, and goals

Maintain lists of tasks, wishes, and planned purchases. Support reminders and progress tracking where infrastructure permits. Example: a savings goal for a MacBook, with a target amount and a suggested savings plan. Do not invent the user's balance or income.

## 12. Technical direction

Prefer a simple, maintainable, low-cost implementation. A Python Telegram bot using a modern framework such as aiogram 3 and SQLite is a reasonable starting point, with clear separation between:
- Telegram handlers and keyboards.
- Main agent / routing.
- Specialist agents and tool adapters.
- Data models and persistence.
- Finance ledger, deposits, and analytics.
- OCR / receipt processing.
- External data providers.
- Configuration and deployment.

Use environment variables for secrets. Include setup instructions suitable for an Android phone wherever possible. External model APIs, OCR services, hosting, flight search, and other data providers may have costs or regional restrictions; do not promise that every capability can run for free. Prefer free/local options when practical and explain trade-offs.

## 13. Development and safety principles

- Build incrementally, test each feature, and document how to run it.
- Never expose secrets in source code, logs, screenshots, or commits.
- Keep financial records private and minimize collected data.
- Require explicit confirmation before consequential actions or sharing personal data.
- Do not perform banking transactions or open financial products on the user's behalf.
- Clearly label estimates, stale data, and uncertain OCR or review analysis.
- Do not claim a feature is complete, connected, or deployed until it has been tested.
- The user prefers maximum assistant-led implementation and concise, step-by-step instructions for any actions they must perform.

## 14. Next implementation steps

1. Confirm repository privacy before adding any sensitive configuration (this specification itself contains no secrets).
2. Create the initial application structure and dependency manifest.
3. Implement a minimal Telegram bot with environment-based configuration, health/start commands, and the requested menu.
4. Add SQLite persistence and core records for tasks, wishes, grades, income, expenses, transfers, deposits, and purchases.
5. Add natural-language intent routing with confirmation before saving ambiguous financial entries.
6. Add specialist features incrementally, beginning with reliable local records and calculations before external integrations.
7. Configure deployment and Telegram webhook/polling only after the user provides credentials through a secure secrets mechanism.
