---
name: saas-redesign
description: Redesign the inventory app's Vue 3 UI into a modern SaaS layout with a left vertical navigation sidebar (replacing the top nav), a consistent spacing scale, and polished professional styling. Use when asked to restyle, modernize, or polish the UI, or to move the top nav into a sidebar.
---

# SaaS Redesign: Sidebar Layout

This skill turns the Factory Inventory app's top-nav layout into a SaaS-style shell: a fixed vertical sidebar on the left, a slim top bar, a sticky filter bar, and a content area built on design tokens. All values (colors, spacing, sizes, icons) come from [design-tokens.md](design-tokens.md). Read it before you start.

## Scope and Guardrails

- **Visual and layout only.** Do not change routes in `client/src/main.js`, `client/src/api.js`, the composables (`useFilters`, `useI18n`, `useAuth`), or any data-fetching or computed logic in the views.
- **Keep i18n intact.** Every visible label stays behind `t()`. The Reports nav link is currently hard-coded as `Reports` in `App.vue`. Add `nav.reports` to both `client/src/locales/en.js` (`'Reports'`) and `client/src/locales/ja.js` (`'レポート'`), and use `t('nav.reports')`.
- **No emojis in the UI.** Icons are inline SVG only. Do not add an icon library or any npm dependency.
- **Delegate `.vue` edits.** CLAUDE.md requires every create or significant edit of a `.vue` file to go to the **vue-expert** agent. Give it the relevant step(s) below and point it at `.claude/skills/saas-redesign/design-tokens.md`. You may edit the `.js` locale files directly.
- **Comment non-obvious layout logic** (breakpoint behavior, z-index choices, sticky offsets), per CLAUDE.md.
- **Keep the existing palette.** Slate neutrals and green/blue/yellow/red status colors. Don't introduce new brand colors.

## Current Structure (what you are replacing)

| Piece | Location | Notes |
|---|---|---|
| Top nav | `client/src/App.vue`: `header.top-nav` > `.nav-container` | Contains `.logo` (h1 `nav.companyName` + `.subtitle` `nav.subtitle`), `nav.nav-tabs` with 6 `router-link`s, `<LanguageSwitcher />`, `<ProfileMenu />` |
| Active link | `App.vue` | Manual `:class="{ active: $route.path === '/...' }"` on each link |
| Global styles | `App.vue` **unscoped** `<style>` | `.page-header`, `.stats-grid`, `.stat-card`, `.card`, `.card-header`, `.table-container`, `.badge.*`, `.loading`, `.error`. Every view relies on these |
| Filter bar | `client/src/components/FilterBar.vue` | `position: sticky; top: 70px; z-index: 90`. The 70px is the top-nav height |
| Dropdowns | `ProfileMenu.vue`, `LanguageSwitcher.vue` | `position: absolute; z-index: 1000` |
| Modals | `components/*Modal.vue` | `position: fixed; z-index: 2000` |
| Routes | `client/src/main.js` | `/` Overview, `/inventory`, `/orders`, `/spending` (Finance), `/demand` (Demand Forecast), `/reports` |

## Pre-flight

1. Make sure both servers are running (use the `start` skill if they aren't). Frontend: `http://localhost:3000`, API: `http://localhost:8001`.
2. Using the Playwright MCP tools (`mcp__playwright__*`), take **baseline screenshots** of all 6 routes at 1440px and 768px widths. Save them to the session scratchpad, not the repo. They are your before/after reference.
3. Note any console errors that already exist, so you don't attribute them to the redesign.

## Step 1: Design Tokens

In `App.vue`'s global `<style>`, add a `:root { ... }` block with every custom property listed in [design-tokens.md](design-tokens.md) (colors, `--space-*`, `--radius-*`, `--shadow-*`, `--text-*`, layout constants, `--z-*`).

Then replace hard-coded values in App.vue's global classes with these tokens. For example, `padding: 1.5rem 2rem` becomes `padding: var(--space-6) var(--space-8)`, and `#e2e8f0` becomes `var(--color-border)`. Don't change the class names: the views depend on them.

## Step 2: App Shell

Restructure `App.vue`'s template into:

```
div.app                      (grid: sidebar column + main column)
├── aside.sidebar            (fixed, full height, dark surface)
│   ├── .sidebar-brand       (company name + subtitle via t())
│   ├── nav.sidebar-nav      (6 router-links: SVG icon + label)
│   └── .sidebar-footer      (collapse toggle button)
├── div.sidebar-backdrop     (mobile drawer only, v-if drawer open)
└── div.app-main
    ├── header.topbar        (hamburger on mobile, current page title, LanguageSwitcher, ProfileMenu)
    ├── <FilterBar />
    └── main.main-content    (<router-view />)
```

Keep `ProfileDetailsModal`, `TasksModal`, and all their props and events, plus all existing `setup()` logic (tasks, auth, i18n), exactly as they are.

- **Active state:** remove the manual `$route.path` comparisons. Use vue-router's `router-link-exact-active` for `/` and `router-link-active` for the other routes. Styling is in design-tokens.md under "Nav item".
- **Page title in the top bar:** derive it from the current route with a computed property that maps the path to the same `nav.*` key the sidebar uses. Don't add route `meta`, because routes are out of scope.
- **Icons:** one inline SVG per link, following "Icons" in design-tokens.md. Mark them `aria-hidden="true"`.
- **Accessibility:** the sidebar `<nav>` gets `aria-label`, and the collapse and hamburger buttons get `aria-label` and `aria-expanded`.
- **Main column offset:** `.app-main` gets `margin-left: var(--sidebar-width)` (or `--sidebar-rail-width` when collapsed), with a width transition.
- Remove the `.top-nav`, `.nav-container`, `.nav-tabs`, and `.logo` styles once nothing uses them.

## Step 3: Responsive Behavior

| Viewport | Sidebar |
|---|---|
| ≥ 1024px | Full width (`--sidebar-width`). The user can collapse it to the rail with the footer toggle |
| 768 to 1023px | Rail only (`--sidebar-rail-width`): icons visible, labels hidden, each link gets a `title` with its label as a tooltip. The toggle is hidden |
| < 768px | Hidden off-canvas (`transform: translateX(-100%)`). The top-bar hamburger opens it as a full-width-label drawer over a backdrop. `.app-main` has no margin |

- Hold state in two `ref`s in App.vue: `isCollapsed` (desktop user preference, saved to `localStorage` under `sidebar-collapsed`) and `isDrawerOpen` (mobile only, not saved).
- Close the drawer on route change (`watch` the route), on backdrop click, and on the `Escape` key. Remove any listeners in `onUnmounted`.
- Do the breakpoint switching in CSS media queries where possible. Only use JS for the user's toggle and drawer state.

## Step 4: FilterBar

In `client/src/components/FilterBar.vue`:
- Change `top: 70px` to `top: var(--topbar-height)` and `z-index: 90` to `var(--z-filterbar)`.
- Align horizontal padding with the content gutter (`--page-gutter`) so the filters line up with the page content.
- Restyle `.filter-select` and `.reset-filters-btn` with the Select and Button specs in design-tokens.md.
- Don't touch the `<option>` values or the `v-model` bindings.

## Step 5: Page Polish

Fix things at the **shared global class** level in `App.vue` first. Only edit a view's scoped styles when they override or conflict with the new look.

- `.page-header`: title `--text-2xl`, weight 700, subtitle `--text-sm` muted, margin-bottom `--space-6`.
- `.stats-grid` / `.stat-card`: gap `--space-5`, card spec from design-tokens.md, label `--text-xs` uppercase muted with letter-spacing, value `--text-2xl` weight 700.
- `.card`, `.card-header`, `.card-title`: Card spec.
- `.table-container` tables: Table spec (sticky-looking header tint, row hover, consistent cell padding).
- `.badge.*`: map every existing variant (`success`, `warning`, `danger`, `info`, `increasing`, `decreasing`, `stable`, `high`, `medium`, `low`) to the status pairs in design-tokens.md. Keep every class name.
- `.loading` / `.error`: center them in the content area and use the muted and danger colors.
- `views/Reports.vue` uses the Options API and its own styles. Only restyle it. Don't convert it to the Composition API.

## Step 6: Layering

Use the z-index scale from design-tokens.md:

| Layer | Token | Value |
|---|---|---|
| Filter bar | `--z-filterbar` | 140 |
| Top bar | `--z-topbar` | 150 |
| Sidebar | `--z-sidebar` | 200 |
| Drawer backdrop (mobile) | `--z-backdrop` | 190 |
| Dropdowns (Profile, Language) | unchanged | 1000 |
| Modals | unchanged | 2000 |

On mobile the drawer sidebar (200) sits above its backdrop (190). Confirm that the ProfileMenu and LanguageSwitcher dropdowns open fully below the top bar and aren't clipped. Neither the top bar nor any ancestor may have `overflow: hidden`.

## Verification Checklist

Run these with the Playwright MCP tools against `http://localhost:3000`:

- [ ] All 6 routes render and the correct sidebar link is highlighted on each, including `/` (exact match only).
- [ ] The top-bar title matches the current page.
- [ ] Changing each of the 4 filters still updates the data on the Dashboard and Orders pages.
- [ ] Switching to Japanese updates the sidebar labels (including Reports), the brand, and the top-bar title.
- [ ] At 1440px: collapse to the rail, reload, and it stays collapsed. Expand it again.
- [ ] At 900px: the rail shows icons only, and hovering a link shows its label.
- [ ] At 390px: the hamburger opens the drawer. Clicking the backdrop, pressing Escape, and following a link each close it.
- [ ] The profile dropdown, language dropdown, Tasks modal, and Profile Details modal display fully and on top.
- [ ] Opening a detail modal from Inventory and from the Dashboard backlog still works.
- [ ] No new console errors compared with the baseline.
- [ ] No emojis anywhere in the UI.
- [ ] After-screenshots at 1440px and 768px for all 6 routes, compared side by side with the baseline.

## Report Back

Tell the user:
1. The files changed, with a one-line summary of each.
2. Where the before/after screenshots are (full absolute paths).
3. Any checklist item that failed or was skipped, and why.
4. Anything deliberately deferred, such as view-specific layouts that need a dedicated pass.
