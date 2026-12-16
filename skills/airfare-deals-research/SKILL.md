---
name: airfare-deals-research
description: "Find airfare deals using FlightPowers, Hopper, Google AI."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [airfare, flight-deals, travel, flight-search, price-research, flightpowers]
    related_skills: [research-source-operations]
---

# Airfare Deals Research

## Overview

Research airfare deals using AI-powered and alternative flight discovery tools — tools that go beyond standard OTAs like Google Flights, Skyscanner, or Kayak by offering natural-language queries, flexible date windows, or curated deal cards.

The core pattern: **multi-tool ranked comparison** with explicit notes on what each tool returned vs. what it blocked, so the user can make informed decisions without invented prices.

## When to Use

- User asks for flight deals to a specific destination from a specific origin on specific dates
- User wants to compare AI/alternative discovery tools (FlightPowers, Google AI Deals, Hopper, Skiplagged, etc.)
- User has a complex trip (multi-city, flex dates, 20+ nights) that standard OTAs handle poorly
- User asks to "debug" a tool's query format

## Core Workflow

### 0. Google Flights Deep Links (preferred for exact date combos)

When the user has **fixed departure/return dates** (not flex dates), use Google Flights deep links navigated via `browser_navigate` first. Confirmed working 2026-08-03: all 15 MIA→DPS combos returned live data on first attempt with no bot detection.

**Working URL pattern:**
```
https://www.google.com/travel/flights?hl=en&q=Flights+from+MIA+to+DPS+from+{YYYY-MM-DD}+to+{YYYY-MM-DD}&curr=USD& cabins=e
```

**Extract from snapshot:** cheapest tab price floor, top 3 flight cards (price/airline/stops/duration/layovers), price insight banner, "Other departing flights" runner-ups.

**Key limitations:** Prices are per-person (×3 for family of 3). Card prices stale vs. checkout. "Separate tickets" warnings can appear for multi-airline itineraries — flag if seen.

**See:** `references/google-flights-deep-links-browser-method.md`

### 1. Identify the tools to test

Ranked by typical coverage:
1. **FlightPowers** — natural-language flight search, airport codes required, date-flex engine
2. **Google AI Flight Deals** — deal cards, personalized, origin-specific
3. **Hopper** — price predictions, but bot-blocked on URL-only access
4. **Skiplagged** — error-fare and hidden-city catches
5. **Kayak AI / Skyscanner** — if accessible

### 2. Test FlightPowers first (most flexible natural-language tool)

**Critical constraints to discover per session:**
- Does the tool require airport codes or accept city names?
- Is there a max flex-window (nights) limit? (FlightPowers: 20-night hard limit)
- What date formats are accepted?

**Working query patterns (FlightPowers — confirmed 2026-08-03):**
```
✅ "Miami to DPS August 20 to September 14"         ← works; flex window used
✅ "Miami to DPS depart Aug 20 return Aug 27"       ← explicit dates work
❌ "25 nights from Miami to DPS..."                  ← nights constraint rejected if >20 nights
❌ "Miami to Bali"                                  ← city name rejected; use airport code DPS
```

**FlightPowers confirmed behavior:**
- Airport codes **required** for destination ("Bali" → "please specify airport code for Bali (DPS)")
- Origin city names work ("Miami", "FLL" individually)
- 20-night max flex window — hard limit, cannot be overridden by query syntax
- Default flex window when no nights specified may be much shorter than requested 25-night trip
- The $681 result for MIA→DPS was suspicious for a 32h 2-stop flight — verify before booking

### 3. Test Google AI Flight Deals

- URL: https://www.google.com/travel/flights/deals
- May show personalized domestic deals first; international may require scrolling or not appear
- No Bali/DPS cards? Note "no data found" explicitly — don't imply absence is meaningful

### 4. Test Hopper last

- Direct URL parameters often don't auto-populate (form-fill required)
- Price predictions blocked by bot detection in headless context
- Document as "blocked" not "no data"

### 5. Return ranked findings

Always include:
- Rank | Source | Price | Airline | Stops | Duration | Date Range | URL | Status
- Source URLs for every finding
- Explicit note on verification status (⚠️ = needs selection-stage verification)
- Note tool constraints and what was blocked

## Common Pitfalls

1. **Reporting a FlightPowers flex-window result as an exact-date price** — the flex-window result used a default unknown window, not the requested 25 nights. Flag this clearly.
2. **Citing FlightPowers' 20-night limit as a universal constraint** — it's specific to FlightPowers' API; other tools may allow longer windows.
3. **Assuming Google AI Deals shows international destinations** — deal cards are origin-personalized; domestic-first behavior is common.
4. **Treating a tool-blocked result as "no data"** — explicitly label "blocked by bot detection" so future sessions don't retry the same approach.
5. **Inferring prices for the full trip from a shorter-window sample** — a 7-night sample does not validate a 25-night price.

## Verification Checklist

- [ ] All tool results sourced from live output (never fabricated)
- [ ] Each finding includes source URL
- [ ] Tool constraints documented explicitly
- [ ] Prices labeled with verification status
- [ ] Blocked tools noted separately from "no data found"
- [ ] Results ranked by price with clear criteria
