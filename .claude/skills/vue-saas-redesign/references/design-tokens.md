# Design tokens

Start from the app's existing palette; the values below are neutral defaults to fall back on. Define tokens once in the global stylesheet.

```css
:root {
  /* Spacing: 4px base. Use only these. */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-6: 24px;
  --space-8: 32px;
  --space-12: 48px;

  /* Neutrals */
  --color-bg: #f8fafc;
  --color-surface: #ffffff;
  --color-border: #e2e8f0;
  --color-text: #0f172a;
  --color-text-muted: #64748b;

  /* Accent and status. Reuse the app's own colours where they exist. */
  --color-accent: #2563eb;
  --color-accent-soft: #eff6ff;
  --color-success: #16a34a;
  --color-info: #2563eb;
  --color-warning: #ca8a04;
  --color-danger: #dc2626;

  /* Type */
  --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --text-xs: 0.75rem;
  --text-sm: 0.875rem;
  --text-base: 1rem;
  --text-lg: 1.125rem;
  --text-xl: 1.5rem;

  /* Shape and depth */
  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);

  /* Layout */
  --sidebar-width: 240px;
  --sidebar-width-collapsed: 64px;
  --content-max-width: 1280px;
  --page-padding: var(--space-8);

  /* Sidebar colours (light variant) */
  --sidebar-bg: #ffffff;
  --sidebar-text: #475569;
  --sidebar-text-active: #0f172a;
  --sidebar-item-active-bg: var(--color-accent-soft);
  --sidebar-border: var(--color-border);

  /* z-index scale */
  --z-sidebar: 20;
  --z-overlay: 30;
  --z-modal: 40;
}

/* Dark sidebar variant: apply class "sidebar-dark" to the app root */
.sidebar-dark {
  --sidebar-bg: #0f172a;
  --sidebar-text: #94a3b8;
  --sidebar-text-active: #ffffff;
  --sidebar-item-active-bg: rgba(255, 255, 255, 0.1);
  --sidebar-border: #1e293b;
}
```

## Applying the scale
- Padding, margin and gap in touched files use `var(--space-*)`. Replace odd values (5px, 14px, 18px) with the nearest token.
- Cards: `background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-lg); padding: var(--space-6);` with `--shadow-sm` at most.
- Tables: header row muted, small uppercase text; row padding `var(--space-3) var(--space-4)`; hover background `var(--color-bg)`.
- Buttons: one primary (accent fill), one secondary (border), consistent height (36px) and `--radius-md`; visible `:focus-visible` outline.
- Page header: title `--text-xl` weight 600, description `--text-sm` muted, `var(--space-6)` below.
