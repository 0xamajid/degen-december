# The Plan

## Brainstorming:
    - Each user gets their own wallet
    - Trading pair is USDC/ETH
    - Leverage trading available (PERP DEX)
    - Users don't trade themselves - an agent handles it for them
    - Time period: December 1st - December 24th
    - Everyone starts with 10 USDC
    - Advent calendar: one door opens each day
        - Users see their agent's trades from the last 24h
        - Leaderboard updates accordingly
        - If you run out of money, you're eliminated
    - On December 24th, everyone gets their pot paid out

## User Onboarding
    - Telegram Bot asks questions (approx. 3 min), Q&A doc
        - Questions should be short
        - Many free-text fields
    - All users are then in one TG group

## Agent:
    - pulls info about user from Q&A doc
    - generates trading personality from Q&A doc
    - pulls price from oracle (coingecko API is for free)

    - Input:
        - User info (Q&A doc)
        - ETH price history
        - Web? Twitter?  $ETH Sentiment API?

    - Output:
        - Set trades

## Calendar
    - Door opens at fixed time: 10:00 AM

## UI: Telegram