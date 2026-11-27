# Project Instructions: Monster Hunter Outlanders Helper (mho-helper)

## 1. Tech Stack & Architecture
- **Framework:** React + TypeScript + Vite
- **Styling:** Tailwind CSS v4 (`@import "tailwindcss";`)
- **Routing:** `react-router-dom` using `HashRouter` (`#/currency`, `#/damage`, `#/simulator`) to support GitHub Pages static hosting (`/mho-helper/` base path) without 404 errors.
- **State Management:** Zustand (with URL query string serialization for sharing builds/settings).
- **Backend / Auth:** NONE. Do not introduce Firebase, Supabase, user authentication, or CRUD features.

## 2. Data & Engine Architecture (CRITICAL)
- **Normalized Master Data:** All game data originates from relational Google Sheets tabs (`Skills`, `Skill_Effects`, `Equipments`, `Equipment_Skills`, `Shop_Packages`, `Currency_Rates`) and is compiled into `src/data/game-data.json` via `scripts/sync-sheets.ts`.
- **Strict Separation of Concerns:** Keep calculation logic (`src/engine/currencyCalc.ts`, `src/engine/damageCalc.ts`) completely pure and decoupled from React UI components.
- **Non-Blocking Simulation:** Equipment/skill combination search MUST run inside a Web Worker (`src/engine/simulator.worker.ts`) using pruning/backtracking so the main UI thread never freezes.
- **Generic Icons Only:** Do not fetch or bundle individual equipment images. Map generic weapon/armor category icons by `part` or `type`.

## 3. UI / UX Guidelines
- **Responsive Utility Layout:** Support both desktop (high-density comparison tables, side-by-side A/B calculators) and mobile (clean stacked cards, easy touch controls). Unlike mobile-only apps, utilize full desktop viewport width (`max-w-6xl` or `max-w-7xl`) for simulator results and stat tables.
- **No Unnecessary Animations:** Keep transitions minimal, fast, and data-focused.
- **Scope Guardrails:** Never add tier lists, subjective ratings, news feeds, or walkthrough guides.

## 4. Verification Method
- Rely primarily on static verification (`npm run build`, TypeScript `tsc --noEmit`) to validate changes.
- Before UI components are implemented, verify pure calculation functions in `src/engine/` with clear input/output edge cases.