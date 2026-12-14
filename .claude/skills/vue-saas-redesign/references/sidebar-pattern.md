# Sidebar pattern

## Structure

```
<div class="app-shell" :class="{ collapsed, 'drawer-open': drawerOpen }">
  <header class="mobile-bar">   <!-- visible below 768px only -->
  <div class="overlay">          <!-- visible when drawer is open -->
  <aside class="sidebar">
    brand
    <nav aria-label="Main">
      groups -> label + links
    </nav>
    footer slot: profile, language, collapse toggle
  </aside>
  <main class="content"><router-view /></main>
</div>
```

## Template component (adapt names, routes, icons, i18n)

Keep nav data in an array so adding a page is one line. Replace `t()` with the app's translation function if it has one, or use the plain label.

```vue
<template>
  <aside class="sidebar" :class="{ collapsed, open }" aria-label="Sidebar">
    <div class="brand">
      <span class="brand-mark" aria-hidden="true"></span>
      <span v-if="!collapsed" class="brand-name">App Name</span>
    </div>

    <nav class="nav" aria-label="Main">
      <div v-for="group in groups" :key="group.label" class="nav-group">
        <div v-if="!collapsed" class="nav-group-label">{{ group.label }}</div>
        <router-link
          v-for="item in group.items"
          :key="item.to"
          :to="item.to"
          class="nav-item"
          :title="collapsed ? item.label : null"
          @click="$emit('navigate')"
        >
          <svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true">
            <path :d="item.icon" fill="none" stroke="currentColor" stroke-width="1.75"
                  stroke-linecap="round" stroke-linejoin="round" />
          </svg>
          <span v-if="!collapsed" class="nav-label">{{ item.label }}</span>
        </router-link>
      </div>
    </nav>

    <div class="sidebar-footer">
      <slot name="footer" :collapsed="collapsed" />
      <button class="collapse-toggle" type="button"
              :aria-label="collapsed ? 'Expand sidebar' : 'Collapse sidebar'"
              :aria-expanded="!collapsed" @click="$emit('toggle-collapse')">
        <svg viewBox="0 0 24 24" aria-hidden="true" class="nav-icon">
          <path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="1.75"
                stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>
    </div>
  </aside>
</template>
```

Icon `d` strings: use simple stroke paths (24x24 viewBox) from the project's icon set or a permissively licensed one such as Lucide or Heroicons. Do not use emoji.

## Shell logic (root component)

```js
const STORAGE_KEY = 'sidebar-collapsed'
const collapsed = ref(false)
const drawerOpen = ref(false)

onMounted(() => {
  // localStorage can throw (private mode, blocked storage); fall back to expanded
  try { collapsed.value = localStorage.getItem(STORAGE_KEY) === '1' } catch (e) {}
})

watch(collapsed, (v) => {
  try { localStorage.setItem(STORAGE_KEY, v ? '1' : '0') } catch (e) {}
})

// Close the drawer after navigating so it does not cover the new page
watch(() => route.fullPath, () => { drawerOpen.value = false })

const onKeydown = (e) => { if (e.key === 'Escape') drawerOpen.value = false }
onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
```

On mobile the collapse state is ignored: the drawer is always full width (`--sidebar-width`), because an icon rail in a drawer is not useful.

## Core CSS

```css
.app-shell { display: flex; min-height: 100vh; min-height: 100dvh; background: var(--color-bg); }

.sidebar {
  position: sticky; top: 0; height: 100vh; height: 100dvh;
  width: var(--sidebar-width); flex-shrink: 0;
  display: flex; flex-direction: column;
  background: var(--sidebar-bg); border-right: 1px solid var(--sidebar-border);
  transition: width 0.2s ease; z-index: var(--z-sidebar);
}
.sidebar.collapsed { width: var(--sidebar-width-collapsed); }

.nav { flex: 1; overflow-y: auto; padding: var(--space-3); }
.nav-group + .nav-group { margin-top: var(--space-6); }
.nav-group-label {
  padding: 0 var(--space-3) var(--space-2);
  font-size: var(--text-xs); letter-spacing: 0.06em; text-transform: uppercase;
  color: var(--sidebar-text); opacity: 0.7;
}
.nav-item {
  display: flex; align-items: center; gap: var(--space-3);
  height: 40px; padding: 0 var(--space-3); border-radius: var(--radius-md);
  color: var(--sidebar-text); text-decoration: none; font-size: var(--text-sm);
}
.nav-item:hover { background: var(--sidebar-item-active-bg); }
.nav-item.router-link-exact-active { background: var(--sidebar-item-active-bg); color: var(--sidebar-text-active); font-weight: 600; }
.nav-item:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 2px; }
.nav-icon { width: 20px; height: 20px; flex-shrink: 0; }

/* min-width: 0 lets wide tables scroll inside the content area instead of overflowing the page */
.content { flex: 1; min-width: 0; padding: var(--page-padding); }
.content > * { max-width: var(--content-max-width); margin-inline: auto; }

.mobile-bar { display: none; }
.overlay { display: none; }

@media (max-width: 768px) {
  .mobile-bar {
    display: flex; align-items: center; gap: var(--space-3);
    position: sticky; top: 0; height: 56px; padding: 0 var(--space-4);
    background: var(--color-surface); border-bottom: 1px solid var(--color-border);
    z-index: var(--z-sidebar);
  }
  .app-shell { flex-direction: column; }
  .sidebar {
    position: fixed; inset: 0 auto 0 0; width: var(--sidebar-width);
    transform: translateX(-100%); transition: transform 0.2s ease; z-index: var(--z-overlay);
  }
  .sidebar.collapsed { width: var(--sidebar-width); }
  .app-shell.drawer-open .sidebar { transform: none; }
  .app-shell.drawer-open .overlay {
    display: block; position: fixed; inset: 0; background: rgba(15, 23, 42, 0.4); z-index: calc(var(--z-overlay) - 1);
  }
  .content { padding: var(--space-4); }
}

@media (prefers-reduced-motion: reduce) {
  .sidebar { transition: none; }
}
```

## Accessibility checklist
- `<nav>` landmark with `aria-label`; icon-only items have a text label via `title` and `aria-label`.
- Toggle buttons are real `<button>`s with `aria-expanded`.
- Drawer: Escape closes, overlay click closes, focus returns to the opening button.
- Active item contrast meets 4.5:1 in both light and dark variants.

## Mapping former header controls
Profile menu and language switcher move into the footer slot. Verify they still open correctly when the sidebar is collapsed (popovers should open to the right, not be clipped by `overflow`). Page-level filter bars stay with their pages; do not move them into the sidebar.
