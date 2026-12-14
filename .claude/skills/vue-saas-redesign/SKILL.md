---
name: vue-saas-redesign
description: Redesign a Vue 3 application's UI into a modern SaaS-style interface with a vertical sidebar on the left instead of a top navigation bar, a consistent spacing and colour system, and a polished professional look. Use this skill whenever the user wants to restyle, modernize, refresh or "make professional" a Vue 3 app, move navigation from a top bar or header to a left sidebar, add a collapsible or mobile-friendly sidebar, introduce design tokens or consistent spacing, or make a dashboard or admin app look like a modern SaaS product, even if they never say "sidebar" or "redesign" explicitly.
---

# Vue 3 SaaS redesign

Turn a Vue 3 app's top-nav layout into a modern SaaS shell: a left sidebar, one shared design system (spacing, colour, type, radius, shadow) and consistently styled shared elements. The goal is a change that feels designed rather than patched, while leaving routes, data loading and business logic exactly as they were.

Why the order below matters: a sidebar dropped onto inconsistent page styling still looks amateur. The tokens come first so every later edit draws from one scale, and the shell comes second so pages only need light touch-ups.

## Scope

Do: the app shell and navigation, a design-token layer, shared element styling (cards, tables, buttons, badges, inputs, modals, page headers), and spacing consistency across views.
Do not, unless the user asks: rewrite per-view layouts, change chart implementations, touch the router paths, API calls, stores or composable logic, or add dependencies.

## Workflow

### 1. Inspect before changing anything
Read, in this order: `package.json` (Vue version, router, any UI library or Tailwind), the entry file and router, the root component (`App.vue`) where the current top nav lives, and one or two representative views. Establish:

- **Styling approach.** Plain CSS, scoped SFC styles, CSS modules, Tailwind, or a component library. Match it. Adding a second styling system makes the codebase worse; if the project uses plain CSS, express the design system as CSS custom properties and do not add a dependency.
- **Existing palette and rules.** Check project docs (`CLAUDE.md`, README, existing variables) for colours, "no emojis" or similar rules. Keep the brand palette and derive the system from it instead of imposing a new one.
- **Nav inventory.** List every nav item, its route, any badge or active-state logic, and every non-nav control in the header (profile menu, language switcher, filters, notifications). Each must end up somewhere in the new layout; losing one is a regression.
- **Where global styles live.** Reuse that file for tokens rather than creating a parallel stylesheet.

Summarise the findings to the user in a few lines before editing, including how you will map header controls into the sidebar.

### 2. Establish design tokens
Add tokens once, in the existing global stylesheet or root component, as CSS custom properties. Read `references/design-tokens.md` for the scale and a starting block. Key points:

- Spacing on a 4px base (4, 8, 12, 16, 24, 32, 48). Use only these values for padding, margin and gap in the files you touch. A single scale is what makes a layout look consistent.
- A neutral grey scale plus one accent colour; semantic status colours (success, info, warning, danger) kept as they already exist in the app where possible.
- One type scale, one radius scale, two or three shadow levels.
- If the project already defines colours, map the tokens onto those values.

### 3. Build the sidebar shell
Read `references/sidebar-pattern.md` for the structure, accessibility requirements and a complete component template. Summary of required behaviour:

- Fixed-width vertical sidebar on the left (about 240px), brand at the top, nav items grouped under small section labels, and a footer area at the bottom holding what used to live in the header (profile, language, etc.).
- Active route highlighted using the router's active state, not hand-rolled path comparison where avoidable.
- Collapsible to an icon rail (about 64px) with a toggle; persist the choice in `localStorage` and guard against it being unavailable. Collapsed items need accessible labels and a tooltip via `title`.
- Below roughly 768px the sidebar becomes an off-canvas drawer opened from a compact top bar, with an overlay, close on route change, close on Escape, and focus returned to the toggle.
- Optional dark sidebar variant driven by a modifier class or token set, so it is a one-line switch rather than a fork.
- Icons as inline SVG (a small local icon component or the icon set already in the project). Respect project rules about emojis; do not use emoji or text glyphs as icons.
- Main content: a scrolling content region with a consistent max width and page padding, so every view starts at the same offset.

Keep the sidebar in its own component file (for example `components/AppSidebar.vue`) and let the root component compose shell plus `<router-view>`. This keeps the root readable and the nav data-driven (an array of `{label, to, icon, group}`), which also makes adding a page a one-line change. Honour i18n: if the app translates labels, keep using its translation function for nav labels.

### 4. Restyle shared elements
Apply the tokens to the shared patterns the app already has: cards, tables, buttons, badges, form inputs, modals, stat tiles, page headers. Prefer editing the shared definition once over per-view overrides. Aim for: subtle borders over heavy shadows, generous padding, clear heading hierarchy, row hover states on tables, visible focus rings, consistent border radius.

Then do a spacing sweep of the views: replace one-off pixel values with tokens where it is a safe, mechanical change, and make page headers uniform. Stop short of restructuring a view.

### 5. Verify
- Run the production build (`npm run build` or the project's equivalent) and fix anything it reports.
- If a browser tool is available, load the app and check every nav item navigates and highlights, collapse and expand, and the mobile width (about 390px). Check the browser console is clean. If no browser is available, say so plainly rather than claiming it works.
- Confirm every control that used to be in the header is reachable.
- Check text contrast on the active nav item and on the dark variant.

## Reporting
Finish with a short summary: files changed, where each former header control now lives, the token file location, how to switch the dark variant, and anything you could not verify. Mention follow-ups you deliberately left out (per-view layout work) so the user can ask for them.

## Pitfalls
- Hard-coding the sidebar width in several places. Put it in a token and reuse it for the content offset, otherwise collapsing breaks the layout.
- Using `100vh` for the shell on mobile; prefer `100dvh` with a `100vh` fallback.
- Forgetting `min-width: 0` on the flex content region, which makes wide tables overflow the page instead of scrolling.
- Leaving the old top nav styles in place; delete what becomes dead.
- Sticky headers or modals with fixed `z-index` values that now collide with the sidebar. Define a small z-index scale.
