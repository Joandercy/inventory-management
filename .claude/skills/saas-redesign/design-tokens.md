# Design Tokens: SaaS Redesign

The single source of values for the `saas-redesign` skill. Define every token below as a CSS custom property on `:root` in `client/src/App.vue`'s global (unscoped) `<style>`, and reference tokens instead of raw values.

## Color

### Neutrals (existing slate palette)

| Token | Value | Use |
|---|---|---|
| `--color-ink` | `#0f172a` | Headings, primary text |
| `--color-text` | `#1e293b` | Body text |
| `--color-text-secondary` | `#334155` | Table cells, secondary emphasis |
| `--color-muted` | `#64748b` | Labels, subtitles, meta text |
| `--color-faint` | `#94a3b8` | Placeholders, disabled |
| `--color-border` | `#e2e8f0` | Card, table, and input borders |
| `--color-subtle` | `#f1f5f9` | Hover fills, table header tint |
| `--color-canvas` | `#f8fafc` | App background |
| `--color-surface` | `#ffffff` | Cards, top bar, filter bar |

### Primary

| Token | Value |
|---|---|
| `--color-primary` | `#2563eb` |
| `--color-primary-hover` | `#1d4ed8` |
| `--color-primary-soft` | `#eff6ff` |

### Status (text / background pairs)

| Status | Text token / value | Background token / value | Badge variants mapped here |
|---|---|---|---|
| Success | `--color-success` `#15803d` | `--color-success-soft` `#f0fdf4` | `success`, `increasing` |
| Info | `--color-info` `#1d4ed8` | `--color-info-soft` `#eff6ff` | `info`, `stable`, `low` |
| Warning | `--color-warning` `#a16207` | `--color-warning-soft` `#fefce8` | `warning`, `medium` |
| Danger | `--color-danger` `#b91c1c` | `--color-danger-soft` `#fef2f2` | `danger`, `decreasing`, `high` |

`low` / `medium` / `high` are priority levels. Today they render blue / orange / red, so `low` maps to Info, not Success. Check how each view uses them. If a view uses `high` in a positive sense (for example, high stock), keep its current meaning and tell the user.

### Sidebar (dark surface)

| Token | Value | Use |
|---|---|---|
| `--sidebar-bg` | `#0f172a` | Sidebar background |
| `--sidebar-border` | `#1e293b` | Dividers inside the sidebar |
| `--sidebar-text` | `#94a3b8` | Inactive link text and icons |
| `--sidebar-text-hover` | `#e2e8f0` | Hovered link |
| `--sidebar-hover-bg` | `#1e293b` | Hovered link fill |
| `--sidebar-active-text` | `#ffffff` | Active link |
| `--sidebar-active-bg` | `rgba(37, 99, 235, 0.16)` | Active link fill |
| `--sidebar-accent` | `#3b82f6` | 3px active indicator bar on the left edge |

## Spacing (4px base)

| Token | Value |
|---|---|
| `--space-1` | `4px` |
| `--space-2` | `8px` |
| `--space-3` | `12px` |
| `--space-4` | `16px` |
| `--space-5` | `20px` |
| `--space-6` | `24px` |
| `--space-8` | `32px` |
| `--space-10` | `40px` |
| `--space-12` | `48px` |

Rules:
- `--page-gutter`: `var(--space-8)` at 1024px and up, `var(--space-6)` from 768 to 1023px, and `var(--space-4)` below 768px. Override it in media queries on `:root`.
- Gap between page sections and cards: `--space-6`. Gap within a grid of stat cards: `--space-5`.
- Card padding: `--space-6` (`--space-5` below 768px).
- Only use values from the scale. Don't use one-off values like `0.813rem` padding or `13px` margins.

## Radius and Shadow

| Token | Value | Use |
|---|---|---|
| `--radius-sm` | `6px` | Inputs, buttons, badges |
| `--radius-md` | `8px` | Nav items, dropdowns |
| `--radius-lg` | `12px` | Cards, modals |
| `--shadow-sm` | `0 1px 2px rgba(15, 23, 42, 0.04), 0 1px 3px rgba(15, 23, 42, 0.06)` | Cards at rest |
| `--shadow-md` | `0 4px 12px rgba(15, 23, 42, 0.08)` | Card hover, dropdowns |

## Typography

Keep the existing font stack: `'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif`.

| Token | Size | Typical use |
|---|---|---|
| `--text-xs` | `12px` | Stat labels (uppercase, `letter-spacing: 0.04em`), badges, table headers |
| `--text-sm` | `13px` | Meta text, filter labels, sidebar subtitle |
| `--text-base` | `14px` | Body, table cells, nav items |
| `--text-md` | `16px` | Card titles, top-bar title |
| `--text-lg` | `20px` | Section headings |
| `--text-xl` | `24px` | Large numbers in dense contexts |
| `--text-2xl` | `30px` | Page titles, stat values |

Weights: 400 body, 500 nav and labels, 600 card titles and table headers, 700 page titles and stat values. Headings get `letter-spacing: -0.02em`. Numbers in tables and stats get `font-variant-numeric: tabular-nums`.

## Layout Constants

| Token | Value |
|---|---|
| `--sidebar-width` | `248px` |
| `--sidebar-rail-width` | `72px` |
| `--topbar-height` | `60px` |
| `--content-max-width` | `1600px` |
| `--transition` | `180ms ease` |

## Z-index

| Token | Value |
|---|---|
| `--z-filterbar` | `140` |
| `--z-topbar` | `150` |
| `--z-backdrop` | `190` |
| `--z-sidebar` | `200` |

Dropdowns (1000) and modals (2000) keep their current values.

## Component Specs

### Sidebar
- Fixed, `top: 0; left: 0; bottom: 0`, width `--sidebar-width`, background `--sidebar-bg`, flex column.
- **Brand block:** height `--topbar-height` so it lines up with the top bar. Padding `0 var(--space-5)`. Company name `--text-md`, weight 700, white; subtitle `--text-xs`, `--sidebar-text`. On the rail, show a 32px rounded square with the company initial instead.
- **Nav list:** padding `var(--space-3)`, gap `var(--space-1)`, `overflow-y: auto`.
- **Footer:** border-top `--sidebar-border`, holds the collapse toggle (a chevron icon that rotates 180deg when collapsed).

### Nav item
- Height `40px`, padding `0 var(--space-3)`, radius `--radius-md`, gap `var(--space-3)` between icon and label.
- `--text-base`, weight 500, color `--sidebar-text`, no underline.
- Hover: `--sidebar-hover-bg` / `--sidebar-text-hover`.
- Active: `--sidebar-active-bg` / `--sidebar-active-text`, plus a 3px `--sidebar-accent` bar on the left edge (`::before`, `border-radius: 0 3px 3px 0`).
- Focus-visible: `outline: 2px solid var(--sidebar-accent); outline-offset: 2px`.
- Rail mode: center the icon, hide the label (`position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0)` so screen readers still read it).

### Top bar
- Sticky `top: 0`, height `--topbar-height`, background `--color-surface`, border-bottom `--color-border`, padding `0 var(--page-gutter)`.
- Left: hamburger (below 768px only), then the page title (`--text-md`, weight 600, `--color-ink`). Right: LanguageSwitcher and ProfileMenu with gap `--space-3`.

### Card
- Background `--color-surface`, border `1px solid var(--color-border)`, radius `--radius-lg`, shadow `--shadow-sm`, padding `--space-6`.
- `.card-header`: flex, space-between, margin-bottom `--space-5`. `.card-title`: `--text-md`, weight 600.
- Clickable cards only: hover `--shadow-md` with a `--transition` transition.

### Table
- Full width, `border-collapse: collapse`.
- `th`: `--text-xs`, uppercase, `letter-spacing: 0.04em`, weight 600, `--color-muted`, background `--color-subtle`, padding `var(--space-3) var(--space-4)`.
- `td`: `--text-base`, `--color-text-secondary`, padding `var(--space-3) var(--space-4)`, border-bottom `--color-border`.
- Row hover: `--color-canvas`. Last row: no border.
- Numeric columns: right-aligned, `tabular-nums`.

### Badge
- `inline-flex`, padding `2px var(--space-2)`, radius `--radius-sm` (or `999px` for pills), `--text-xs`, weight 600.
- Colors come from the status table. No borders.

### Button
- Height `36px`, padding `0 var(--space-4)`, radius `--radius-sm`, `--text-sm`, weight 500.
- Primary: `--color-primary` bg, white text, hover `--color-primary-hover`.
- Secondary (for example, reset filters): `--color-surface` bg, `1px solid var(--color-border)`, `--color-text-secondary`, hover `--color-subtle`.

### Select (filters)
- Height `36px`, padding `0 var(--space-8) 0 var(--space-3)`, radius `--radius-sm`, border `--color-border`, `--text-sm`, background `--color-surface`.
- Focus: border `--color-primary`, `box-shadow: 0 0 0 3px var(--color-primary-soft)`.
- Labels: `--text-xs`, weight 500, `--color-muted`, margin-bottom `--space-1`.

### Filter bar
- Sticky under the top bar, background `--color-surface`, border-bottom `--color-border`, padding `var(--space-3) var(--page-gutter)`.
- Filters sit in a row with gap `--space-4`, wrapping on narrow screens. The reset button aligns to the right end.

## Icons

Inline SVG with `viewBox="0 0 24 24"`, `width="18" height="18"`, `fill="none"`, `stroke="currentColor"`, `stroke-width="1.75"`, `stroke-linecap="round"`, `stroke-linejoin="round"`, `aria-hidden="true"`. Icons inherit the link color, so hover and active states need no extra rules.

| Route | Label key | Icon shape |
|---|---|---|
| `/` | `nav.overview` | 2x2 grid of rounded squares |
| `/inventory` | `nav.inventory` | Box / package (cube outline) |
| `/orders` | `nav.orders` | Clipboard with lines |
| `/spending` | `nav.finance` | Wallet |
| `/demand` | `nav.demandForecast` | Rising trend line with arrow |
| `/reports` | `nav.reports` | Three vertical bars (bar chart) |

Utility icons: hamburger (three horizontal lines), collapse chevron (left-pointing; rotates when collapsed).
