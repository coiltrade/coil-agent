# Coil Market Board: scored US stocks for AI agents

A small, structured market read for AI agents and scripts. Each run returns a market verdict for four books, plus the three highest-scored names in each, as clean dataset rows.

It answers two questions in order: **is this a market to be buying in?** and **which names score highest right now?**

## What you get

The scores come from Coil's board of 650+ US stocks and ETFs (S&P 500, Nasdaq-100 and a macro book of bonds, income, metals and commodities), plus a crypto book. This Actor returns a **sample** of that board, not the whole list.

| `row_type` | What it is |
|---|---|
| `regime` | One per book: the market verdict in plain words. **Read these first.** |
| `name` | Up to three per book: the highest-scored names, with score, state, sector and price. |

A full run writes up to 16 rows. No key or login is needed beyond your Apify account.

## Input

| Field | Default | Meaning |
|---|---|---|
| `book` | `all` | `all`, `spx` (S&P 500), `qqq` (Nasdaq-100), `macro` or `crypto` |
| `includeRegime` | `true` | Include the market verdict row for each book |

```json
{ "book": "spx", "includeRegime": true }
```

## Output

```json
{ "row_type": "regime", "book": "spx", "asof": "YYYY-MM-DD", "published": "YYYY-MM-DD HH:MM:SS", "regime_mode": "RISK_OFF", "verdict": "CASH: ...", "ladder_rung": "CASH" }
{ "row_type": "name", "book": "spx", "asof": "YYYY-MM-DD", "published": "YYYY-MM-DD HH:MM:SS", "sym": "TICKER", "name": "Company name", "sector": "Sector", "opp": 72, "state": "cold", "price": 100.0 }
```

**A book is standing down when regime_mode is RISK_OFF or ladder_rung is CASH.** Check both fields. The names under a book that is standing down are context, not a green light.

- **`regime_mode`**: the market verdict as one word, on every book. `RISK_OFF` means stand down. Other values, such as `SELECTIVE`, are explained by the `verdict` text beside them.
- **`ladder_rung`**: a second check for the S&P 500 and Nasdaq-100 books, where `CASH` means stand down. It is empty for the macro and crypto books, and empty does not mean open.
- **`opp`**: opportunity score, 0 to 100. It describes the setup; it is not a return forecast.
- **`state`**: `firing` (an entry setup is live), `building` (one is forming) or `cold` (none is live). A high score with a `cold` state is common. `firing` doesn't override a book that is standing down. A description, never an instruction.
- **`price`**: the price the board used at `published` (Pacific time). Not a live quote.

## How fresh is it?

The sample refreshes about hourly during US market hours. Running it more often returns the same rows, so once an hour is enough. Outside market hours you get the latest published sample.

## Using it from an AI agent

Ask your agent to read the `regime` rows first, and to skip the names in any book that is standing down. A book is standing down when regime_mode is RISK_OFF or ladder_rung is CASH. An example prompt:

> Run Coil Market Board for all books. A book is standing down when regime_mode is RISK_OFF or ladder_rung is CASH. Tell me which books are standing down and why. For the others, list the top names with their score and state.

## What it doesn't do

It doesn't place orders, connect to a broker, or return stop prices, targets, order sizes or share counts.

## Disclaimer

This is an impersonal research publication, identical for every reader. It is not investment advice, a recommendation to buy or sell, or a promise of any result. Scores describe historical and technical structure, not future returns. You can lose money trading, and an automated agent can lose it faster. The crypto book is a research read only; Coil does not trade it.
