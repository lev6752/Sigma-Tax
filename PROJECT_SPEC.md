# Sigma Tax — Project Memory & Product Specification

Last updated: 2026-12-30

## 1. Product vision

Sigma Tax is a Telegram-based personal AI assistant inspired by Jarvis. The Telegram bot already exists. The goal is to make it a useful assistant that understands natural-language requests, keeps structured personal records, and routes tasks to specialized agents.

The user wants the assistant to do as much implementation work as possible: write and maintain the code, create project structure, and minimize manual setup. The user currently works from an Android phone and prefers simple, step-by-step instructions only when a manual action is unavoidable.

## 2. Current repository state

- GitHub repository: `lev6752/Sigma-Tax`
- Default branch: `main`
- At the last check, the repository was public and contained a README; no application source code had been found.
- Never commit bot tokens, API keys, passwords, database credentials, or other secrets.
- Use environment variables and deployment secret storage for credentials. If the repository remains public, commit only safe source code and documentation.

## 3. Architecture direction

- Telegram bot as the primary user interface.
- A main Jarvis agent interprets requests and routes them to specialized agents.
- Specialized agents should be implemented as controlled modules/configurations with explicit tool permissions, validation, and auditability.
- Do not allow unrestricted arbitrary code execution or unrestricted access to personal/financial data.
- Prefer free and open-source components where practical, while clearly identifying any hosting, API, or service that may incur costs.
- Keep external integrations behind adapters so providers can be replaced when availability changes.
- Use persistent storage for user-approved records; begin with a simple database suitable for a small deployment and allow future migration.

## 4. Telegram interface

Provide a clear menu with sections such as:
- My tasks
- My wishes and goals
- My purchases
- My finances
- Income
- Expenses
- My deposits
- Analytics
- My studies
- Cinema and leisure
- Travel

The bot should also accept natural-language messages rather than requiring users to navigate menus for every action.

## 5. Specialized capabilities

### 5.1 Study assistant
- Save grades that the user sends.
- Calculate averages and show grades by subject and period.
- Show trends and subjects that may need more attention.
- Estimate likely final grades when enough data and the school's grading rules are known.
- Help the user review and learn material.

### 5.2 Cinema and leisure
- Find new films, trailers, release dates, and relevant entertainment information.
- Find affordable cinema and theatre tickets.
- Focus on Russia and clearly show location, date, price, and source freshness where available.

### 5.3 Travel
- Search and compare affordable flights and accommodation.
- Compare total cost, conditions, reviews, and relevant restrictions.
- Focus on Russia and Russian cities/services where applicable.
- Never claim availability or prices are live unless verified from a current source.

### 5.4 Shopping assistant
- Compare products and prices across Russian shops and marketplaces.
- Evaluate review quality, repeated complaints, seller reputation, warranty, returns, delivery, and value for money.
- Do not rank solely by the lowest price.
- Show source and freshness of price/review information.

### 5.5 Tasks, wishes, and goals
- Maintain user-approved task lists, wish lists, and goals.
- Support saving goals, progress tracking, and simple plans (for example, saving toward a planned purchase).
- Ask before making consequential changes or deleting records.

### 5.6 Personal finance
- Record income, expenses, refunds, and transfers using natural-language messages.
- Examples:
  - A received gift is income.
  - A purchase is an expense.
  - Moving the user's own money into a deposit is an internal transfer, not an expense.
  - A returned payment is a refund and should be linked to the original purchase where possible.
- Categorize transactions and provide daily, weekly, monthly, and yearly summaries.
- Support budgets and spending analytics.
- Receipt-photo OCR should extract merchant, date, line items, prices, and total; show a review step and allow corrections before saving.
- Never silently save uncertain OCR results as confirmed financial records.

### 5.7 Deposits and savings
- Maintain a register of deposits with bank, principal, rate, term, capitalization, opening/maturity dates, top-ups, withdrawals, and accrued interest.
- Estimate returns using the actual deposit terms and clearly state assumptions.
- Compare current Russian bank offers using up-to-date sources.
- Compare more than the headline rate: term, amount, capitalization, minimum balance, top-ups, withdrawals, early closure rules, offer validity, and deposit insurance.
- Clearly distinguish estimates from confirmed bank terms.

## 6. Security and permissions

- Never ask the user to share bank passwords, card CVV, SMS codes, or authentication secrets in chat.
- Never store credentials in source code or public Git history.
- Any real financial action must require explicit user confirmation. Do not autonomously transfer money, open deposits, or execute payments.
- Agents must receive only the minimum permissions and data needed for their task.
- Keep a clear confirmation step before consequential actions and destructive changes.

## 7. Implementation principles

- Build incrementally, starting with a reliable bot foundation, configuration via environment variables, persistent storage, command/menu handlers, and safe message routing.
- Add finance and study records with clear data models and validation.
- Add OCR and external search integrations behind replaceable interfaces.
- Include setup instructions suitable for a phone-first workflow.
- Do not claim the bot is deployed or connected to Telegram runtime until that has been verified.
- Do not claim an external API, hosting provider, or integration is free unless its current terms have been checked.

## 8. Immediate development direction

1. Inspect the repository and preserve existing work.
2. Establish the bot framework and safe configuration structure.
3. Add the main menu and basic message routing.
4. Add persistent data models for tasks, goals, grades, transactions, and deposits.
5. Add specialist modules incrementally, with tests and explicit permission boundaries.
6. Document deployment and secret configuration without placing secrets in the repository.
