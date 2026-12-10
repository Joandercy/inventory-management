<template>
  <!-- is-collapsed only takes effect at >=1024px (see media queries); is-drawer-open only below 768px -->
  <div class="app" :class="{ 'is-collapsed': isCollapsed }">
    <aside id="app-sidebar" class="sidebar" :class="{ 'is-open': isDrawerOpen }">
      <div class="sidebar-brand">
        <!-- Full brand is hidden in rail mode; the initial mark replaces it -->
        <div class="brand-full">
          <span class="brand-name">{{ t('nav.companyName') }}</span>
          <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
        </div>
        <span class="brand-mark" aria-hidden="true">{{ brandInitial }}</span>
      </div>

      <nav class="sidebar-nav" aria-label="Primary navigation">
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          :title="t(item.labelKey)"
          class="nav-item"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            width="18"
            height="18"
            fill="none"
            stroke="currentColor"
            stroke-width="1.75"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path v-for="d in item.icon" :key="d" :d="d" />
          </svg>
          <span class="nav-label">{{ t(item.labelKey) }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <button
          type="button"
          class="collapse-toggle"
          :aria-label="isCollapsed ? 'Expand sidebar' : 'Collapse sidebar'"
          :aria-expanded="String(!isCollapsed)"
          aria-controls="app-sidebar"
          @click="toggleCollapsed"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            width="18"
            height="18"
            fill="none"
            stroke="currentColor"
            stroke-width="1.75"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path d="M15 6l-6 6 6 6" />
          </svg>
        </button>
      </div>
    </aside>

    <div v-if="isDrawerOpen" class="sidebar-backdrop" @click="closeDrawer"></div>

    <div class="app-main">
      <header class="topbar">
        <div class="topbar-left">
          <button
            type="button"
            class="hamburger"
            aria-label="Open navigation menu"
            aria-controls="app-sidebar"
            :aria-expanded="String(isDrawerOpen)"
            @click="isDrawerOpen = !isDrawerOpen"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 24 24"
              width="18"
              height="18"
              fill="none"
              stroke="currentColor"
              stroke-width="1.75"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>
          <h1 class="topbar-title">{{ pageTitle }}</h1>
        </div>
        <div class="topbar-actions">
          <LanguageSwitcher />
          <ProfileMenu
            @show-profile-details="showProfileDetails = true"
            @show-tasks="showTasks = true"
          />
        </div>
      </header>
      <FilterBar />
      <main class="main-content">
        <router-view />
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const route = useRoute()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    // Sidebar nav definition. Icons are arrays of SVG path data (24x24 viewBox, stroke-only).
    const navItems = [
      { to: '/', labelKey: 'nav.overview', icon: [
        'M5 4h4a1 1 0 011 1v4a1 1 0 01-1 1H5a1 1 0 01-1-1V5a1 1 0 011-1z',
        'M15 4h4a1 1 0 011 1v4a1 1 0 01-1 1h-4a1 1 0 01-1-1V5a1 1 0 011-1z',
        'M5 14h4a1 1 0 011 1v4a1 1 0 01-1 1H5a1 1 0 01-1-1v-4a1 1 0 011-1z',
        'M15 14h4a1 1 0 011 1v4a1 1 0 01-1 1h-4a1 1 0 01-1-1v-4a1 1 0 011-1z'
      ] },
      { to: '/inventory', labelKey: 'nav.inventory', icon: [
        'M21 8l-9-5-9 5v8l9 5 9-5z', 'M3 8l9 5 9-5', 'M12 13v8'
      ] },
      { to: '/orders', labelKey: 'nav.orders', icon: [
        'M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2',
        'M10 3h4a1 1 0 011 1v2a1 1 0 01-1 1h-4a1 1 0 01-1-1V4a1 1 0 011-1z',
        'M9 12h6', 'M9 16h6'
      ] },
      { to: '/spending', labelKey: 'nav.finance', icon: [
        'M4 7a2 2 0 012-2h12v4',
        'M4 7v10a2 2 0 002 2h14V9H6a2 2 0 01-2-2z',
        'M16 14h.01'
      ] },
      { to: '/demand', labelKey: 'nav.demandForecast', icon: [
        'M3 17l6-6 4 4 8-8', 'M15 7h6v6'
      ] },
      { to: '/reports', labelKey: 'nav.reports', icon: [
        'M6 20v-8', 'M12 20V4', 'M18 20v-6'
      ] }
    ]

    // Top-bar title: same nav.* key as the sidebar link for the current path
    const pageTitle = computed(() => {
      const item = navItems.find(i => i.to === route.path)
      return item ? t(item.labelKey) : ''
    })

    const brandInitial = computed(() => (t('nav.companyName') || '').charAt(0).toUpperCase())

    // Desktop collapse preference (persisted) and mobile drawer state (not persisted)
    const readCollapsed = () => {
      try {
        return localStorage.getItem('sidebar-collapsed') === 'true'
      } catch (e) {
        return false
      }
    }
    const isCollapsed = ref(readCollapsed())
    const isDrawerOpen = ref(false)

    const toggleCollapsed = () => {
      isCollapsed.value = !isCollapsed.value
      try {
        localStorage.setItem('sidebar-collapsed', String(isCollapsed.value))
      } catch (e) {
        // storage unavailable; preference just won't persist
      }
    }

    const closeDrawer = () => {
      isDrawerOpen.value = false
    }

    watch(() => route.path, closeDrawer)

    const onKeydown = (event) => {
      if (event.key === 'Escape') closeDrawer()
    }

    onMounted(() => {
      loadTasks()
      window.addEventListener('keydown', onKeydown)
    })

    onUnmounted(() => {
      window.removeEventListener('keydown', onKeydown)
    })

    return {
      t,
      navItems,
      pageTitle,
      brandInitial,
      isCollapsed,
      isDrawerOpen,
      toggleCollapsed,
      closeDrawer,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
/* ===== Design tokens (see .claude/skills/saas-redesign/design-tokens.md) ===== */
:root {
  /* Neutrals */
  --color-ink: #0f172a;
  --color-text: #1e293b;
  --color-text-secondary: #334155;
  --color-muted: #64748b;
  --color-faint: #94a3b8;
  --color-border: #e2e8f0;
  --color-subtle: #f1f5f9;
  --color-canvas: #f8fafc;
  --color-surface: #ffffff;

  /* Primary */
  --color-primary: #2563eb;
  --color-primary-hover: #1d4ed8;
  --color-primary-soft: #eff6ff;

  /* Status */
  --color-success: #15803d;
  --color-success-soft: #f0fdf4;
  --color-info: #1d4ed8;
  --color-info-soft: #eff6ff;
  --color-warning: #a16207;
  --color-warning-soft: #fefce8;
  --color-danger: #b91c1c;
  --color-danger-soft: #fef2f2;

  /* Sidebar */
  --sidebar-bg: #0f172a;
  --sidebar-border: #1e293b;
  --sidebar-text: #94a3b8;
  --sidebar-text-hover: #e2e8f0;
  --sidebar-hover-bg: #1e293b;
  --sidebar-active-text: #ffffff;
  --sidebar-active-bg: rgba(37, 99, 235, 0.16);
  --sidebar-accent: #3b82f6;

  /* Spacing (4px base) */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;
  --space-12: 48px;

  /* Radius and shadow */
  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.04), 0 1px 3px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);

  /* Typography */
  --text-xs: 12px;
  --text-sm: 13px;
  --text-base: 14px;
  --text-md: 16px;
  --text-lg: 20px;
  --text-xl: 24px;
  --text-2xl: 30px;

  /* Layout */
  --sidebar-width: 248px;
  --sidebar-rail-width: 72px;
  --topbar-height: 60px;
  --content-max-width: 1600px;
  --transition: 180ms ease;
  --page-gutter: var(--space-8);

  /*
   * Z-index scale. Dropdowns (ProfileMenu/LanguageSwitcher, 1000) and modals (2000)
   * keep their own values. The top bar and filter bar are each a stacking context,
   * so dropdowns inside the top bar render above the filter bar and content.
   * Mobile drawer: sidebar (200) sits above its backdrop (190), both above the top bar (150).
   */
  --z-filterbar: 140;
  --z-topbar: 150;
  --z-backdrop: 190;
  --z-sidebar: 200;
}

/* Page gutter steps down with the viewport; matches the sidebar breakpoints below */
@media (max-width: 1023px) {
  :root { --page-gutter: var(--space-6); }
}
@media (max-width: 767px) {
  :root { --page-gutter: var(--space-4); }
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  background: var(--color-canvas);
  color: var(--color-text);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* ===== App shell ===== */

/*
 * --sb-w is the width the main column reserves for the sidebar.
 *   >=1024px: full width, or the rail when the user collapsed it
 *   768-1023px: always the rail
 *   <768px: 0 (sidebar becomes an off-canvas drawer)
 */
.app {
  --sb-w: var(--sidebar-width);
  min-height: 100vh;
}

.app.is-collapsed {
  --sb-w: var(--sidebar-rail-width);
}

@media (max-width: 1023px) {
  .app,
  .app.is-collapsed {
    --sb-w: var(--sidebar-rail-width);
  }
}

@media (max-width: 767px) {
  .app,
  .app.is-collapsed {
    --sb-w: 0px;
  }
}

.app-main {
  margin-left: var(--sb-w);
  min-width: 0;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  transition: margin-left var(--transition);
}

/* ===== Sidebar ===== */

.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: var(--sb-w);
  background: var(--sidebar-bg);
  display: flex;
  flex-direction: column;
  z-index: var(--z-sidebar);
  transition: width var(--transition), transform var(--transition), visibility var(--transition);
}

.sidebar-brand {
  height: var(--topbar-height);
  flex-shrink: 0;
  padding: 0 var(--space-5);
  display: flex;
  align-items: center;
  border-bottom: 1px solid var(--sidebar-border);
}

.brand-full {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.brand-name {
  font-size: var(--text-md);
  font-weight: 700;
  color: var(--sidebar-active-text);
  letter-spacing: -0.02em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-subtitle {
  font-size: var(--text-xs);
  color: var(--sidebar-text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-mark {
  display: none;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-md);
  background: var(--color-primary);
  color: var(--sidebar-active-text);
  font-size: var(--text-md);
  font-weight: 700;
  align-items: center;
  justify-content: center;
}

.sidebar-nav {
  flex: 1;
  padding: var(--space-3);
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  overflow-y: auto;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 40px;
  flex-shrink: 0;
  padding: 0 var(--space-3);
  border-radius: var(--radius-md);
  font-size: var(--text-base);
  font-weight: 500;
  color: var(--sidebar-text);
  text-decoration: none;
  transition: background-color var(--transition), color var(--transition);
}

.nav-item svg {
  flex-shrink: 0;
}

.nav-label {
  white-space: nowrap;
}

.nav-item:hover {
  background: var(--sidebar-hover-bg);
  color: var(--sidebar-text-hover);
}

/* '/' is a prefix of every path, so it only matches exactly; other links use the (prefix) active class */
.nav-item.router-link-exact-active,
.nav-item.router-link-active:not([href="/"]) {
  background: var(--sidebar-active-bg);
  color: var(--sidebar-active-text);
}

.nav-item.router-link-exact-active::before,
.nav-item.router-link-active:not([href="/"])::before {
  content: '';
  position: absolute;
  left: calc(var(--space-3) * -1);
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--sidebar-accent);
}

.nav-item:focus-visible,
.collapse-toggle:focus-visible {
  outline: 2px solid var(--sidebar-accent);
  outline-offset: 2px;
}

.sidebar-footer {
  flex-shrink: 0;
  padding: var(--space-3);
  border-top: 1px solid var(--sidebar-border);
  display: flex;
}

.collapse-toggle {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: none;
  border-radius: var(--radius-md);
  color: var(--sidebar-text);
  cursor: pointer;
  transition: background-color var(--transition), color var(--transition);
}

.collapse-toggle:hover {
  background: var(--sidebar-hover-bg);
  color: var(--sidebar-text-hover);
}

.collapse-toggle svg {
  transition: transform var(--transition);
}

.app.is-collapsed .collapse-toggle svg {
  transform: rotate(180deg);
}

.sidebar-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.5);
  z-index: var(--z-backdrop);
}

/*
 * Rail mode: icons only. Labels stay in the DOM (visually hidden) for screen readers.
 * Applies at >=1024px when collapsed, and always at 768-1023px.
 * The two selectors lists below must stay in sync (media queries cannot be combined with the class).
 */
@media (min-width: 1024px) {
  .app.is-collapsed .sidebar-brand { justify-content: center; padding: 0; }
  .app.is-collapsed .brand-full { display: none; }
  .app.is-collapsed .brand-mark { display: flex; }
  .app.is-collapsed .nav-item { justify-content: center; padding: 0; }
  .app.is-collapsed .nav-item::before { left: calc(var(--space-3) * -1); }
  .app.is-collapsed .nav-label {
    position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0);
  }
  .app.is-collapsed .sidebar-footer { justify-content: center; }
}

@media (min-width: 768px) and (max-width: 1023px) {
  .sidebar-brand { justify-content: center; padding: 0; }
  .brand-full { display: none; }
  .brand-mark { display: flex; }
  .nav-item { justify-content: center; padding: 0; }
  .nav-label {
    position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0);
  }
  /* Collapse toggle is meaningless when the rail is forced */
  .sidebar-footer { display: none; }
}

/* Mobile: off-canvas drawer. visibility keeps the closed drawer out of the tab order. */
@media (max-width: 767px) {
  .sidebar {
    width: var(--sidebar-width);
    transform: translateX(-100%);
    visibility: hidden;
  }
  .sidebar.is-open {
    transform: translateX(0);
    visibility: visible;
  }
  .sidebar-footer { display: none; }
}

@media (min-width: 768px) {
  .sidebar-backdrop { display: none; }
}

/* ===== Top bar ===== */

.topbar {
  position: sticky;
  top: 0;
  z-index: var(--z-topbar);
  height: var(--topbar-height);
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  padding: 0 var(--page-gutter);
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
  /* No overflow:hidden here or on any ancestor: the profile/language dropdowns extend below the bar */
}

.topbar-left {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-width: 0;
}

.topbar-title {
  font-size: var(--text-md);
  font-weight: 600;
  color: var(--color-ink);
  letter-spacing: -0.02em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.topbar-actions {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.hamburger {
  display: none;
  width: 36px;
  height: 36px;
  align-items: center;
  justify-content: center;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-secondary);
  cursor: pointer;
}

.hamburger:hover {
  background: var(--color-subtle);
}

@media (max-width: 767px) {
  .hamburger { display: flex; }
}

/* ===== Content area ===== */

.main-content {
  flex: 1;
  width: 100%;
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: var(--space-6) var(--page-gutter);
}

.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: var(--text-2xl);
  font-weight: 700;
  color: var(--color-ink);
  margin-bottom: var(--space-1);
  letter-spacing: -0.02em;
}

.page-header p {
  color: var(--color-muted);
  font-size: var(--text-sm);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-5);
  margin-bottom: var(--space-6);
}

.stat-card {
  background: var(--color-surface);
  padding: var(--space-5);
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  transition: box-shadow var(--transition), border-color var(--transition);
}

.stat-card:hover {
  box-shadow: var(--shadow-md);
}

.stat-label {
  color: var(--color-muted);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-bottom: var(--space-2);
}

.stat-value {
  font-size: var(--text-2xl);
  font-weight: 700;
  color: var(--color-ink);
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
}

.stat-card.warning .stat-value { color: var(--color-warning); }
.stat-card.success .stat-value { color: var(--color-success); }
.stat-card.danger .stat-value { color: var(--color-danger); }
.stat-card.info .stat-value { color: var(--color-primary); }

.card {
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  margin-bottom: var(--space-6);
}

@media (max-width: 767px) {
  .card { padding: var(--space-5); }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-5);
  padding-bottom: var(--space-4);
  border-bottom: 1px solid var(--color-border);
}

.card-title {
  font-size: var(--text-md);
  font-weight: 600;
  color: var(--color-ink);
  letter-spacing: -0.02em;
}

.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: var(--color-subtle);
}

th {
  text-align: left;
  padding: var(--space-3) var(--space-4);
  font-weight: 600;
  color: var(--color-muted);
  font-size: var(--text-xs);
  text-transform: uppercase;
  letter-spacing: 0.04em;
  white-space: nowrap;
}

td {
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--color-border);
  color: var(--color-text-secondary);
  font-size: var(--text-base);
  font-variant-numeric: tabular-nums;
}

tbody tr:last-child td {
  border-bottom: none;
}

tbody tr {
  transition: background-color var(--transition);
}

tbody tr:hover {
  background: var(--color-canvas);
}

/* Badges: success/increasing, info/stable/low, warning/medium, danger/decreasing/high */
.badge {
  display: inline-flex;
  align-items: center;
  padding: 2px var(--space-2);
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.02em;
  white-space: nowrap;
}

.badge.success,
.badge.increasing {
  background: var(--color-success-soft);
  color: var(--color-success);
}

.badge.info,
.badge.stable,
.badge.low {
  background: var(--color-info-soft);
  color: var(--color-info);
}

.badge.warning,
.badge.medium {
  background: var(--color-warning-soft);
  color: var(--color-warning);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--color-danger-soft);
  color: var(--color-danger);
}

.loading {
  text-align: center;
  padding: var(--space-12);
  color: var(--color-muted);
  font-size: var(--text-base);
}

.error {
  background: var(--color-danger-soft);
  border: 1px solid var(--color-danger-soft);
  color: var(--color-danger);
  padding: var(--space-4);
  border-radius: var(--radius-md);
  margin: var(--space-4) 0;
  font-size: var(--text-base);
  text-align: center;
}
</style>
