<template>
  <nav class="navbar">
    <div class="navbar-inner">
      <div class="navbar-left">
        <button class="menu-toggle" @click="$emit('toggle-sidebar')">
          <span class="hamburger"></span>
        </button>
        <router-link to="/" class="logo">
          <span class="logo-icon">FX</span>
          <span class="logo-text">ForumX</span>
        </router-link>
      </div>

      <div class="navbar-center">
        <div class="search-bar">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search discussions..."
            @keyup.enter="performSearch"
            @input="onSearchInput"
          />
          <button class="search-btn" @click="performSearch">Search</button>
          <div v-if="suggestions.length" class="search-suggestions">
            <a
              v-for="(s, idx) in suggestions"
              :key="idx"
              class="suggestion-item"
              @click="goToSuggestion(s)"
            >
              {{ s.title }}
            </a>
          </div>
        </div>
      </div>

      <div class="navbar-right">
        <template v-if="isAuthenticated">
          <router-link to="/notifications" class="nav-icon" title="Notifications">
            <span class="icon">&#128276;</span>
            <span v-if="unreadCount > 0" class="badge-count">{{ unreadCount }}</span>
          </router-link>
          <div class="user-menu" v-click-outside="() => (menuOpen = false)">
            <button class="user-btn" @click="menuOpen = !menuOpen">
              <img
                v-if="currentUser.avatar"
                :src="currentUser.avatar"
                :alt="currentUser.username"
                class="user-avatar"
              />
              <span v-else class="avatar-placeholder">{{ currentUser.username[0].toUpperCase() }}</span>
              <span class="username">{{ currentUser.username }}</span>
            </button>
            <div v-if="menuOpen" class="dropdown-menu">
              <router-link :to="`/profile/${currentUser.username}`" @click="menuOpen = false">
                My Profile
              </router-link>
              <router-link v-if="isModerator" to="/moderation" @click="menuOpen = false">
                Moderation
              </router-link>
              <a href="#" @click.prevent="logout">Logout</a>
            </div>
          </div>
        </template>
        <template v-else>
          <button class="btn-primary" @click="showLogin = true">Login</button>
          <button class="btn-secondary" @click="showRegister = true">Register</button>
        </template>
      </div>
    </div>
  </nav>
</template>

<script>
import { ref, computed } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { postApi } from '../../api/postApi'

export default {
  name: 'Navbar',
  emits: ['toggle-sidebar'],
  setup() {
    const store = useStore()
    const router = useRouter()
    const searchQuery = ref('')
    const suggestions = ref([])
    const menuOpen = ref(false)
    const showLogin = ref(false)
    const showRegister = ref(false)
    const unreadCount = ref(0)

    const isAuthenticated = computed(() => store.getters['auth/isAuthenticated'])
    const currentUser = computed(() => store.getters['auth/currentUser'])
    const isModerator = computed(() => store.getters['auth/isModerator'])

    let debounceTimer = null
    const onSearchInput = () => {
      clearTimeout(debounceTimer)
      debounceTimer = setTimeout(async () => {
        if (searchQuery.value.length >= 2) {
          try {
            const res = await postApi.searchSuggest(searchQuery.value)
            suggestions.value = res.data.suggestions || []
          } catch {
            suggestions.value = []
          }
        } else {
          suggestions.value = []
        }
      }, 300)
    }

    const performSearch = () => {
      if (searchQuery.value.trim()) {
        suggestions.value = []
        router.push({ name: 'Search', query: { q: searchQuery.value } })
      }
    }

    const goToSuggestion = (suggestion) => {
      suggestions.value = []
      searchQuery.value = ''
      router.push({ name: 'Search', query: { q: suggestion.title } })
    }

    const logout = () => {
      store.dispatch('auth/logout')
      menuOpen.value = false
      router.push('/')
    }

    return {
      searchQuery,
      suggestions,
      menuOpen,
      showLogin,
      showRegister,
      unreadCount,
      isAuthenticated,
      currentUser,
      isModerator,
      onSearchInput,
      performSearch,
      goToSuggestion,
      logout,
    }
  },
}
</script>

<style scoped>
.navbar {
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: var(--shadow-sm);
}

.navbar-inner {
  max-width: var(--max-width);
  margin: 0 auto;
  display: flex;
  align-items: center;
  padding: 0 16px;
  height: 60px;
  gap: 16px;
}

.navbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.menu-toggle {
  display: none;
  background: none;
  padding: 8px;
}

.hamburger {
  display: block;
  width: 20px;
  height: 2px;
  background: var(--text-primary);
  position: relative;
}
.hamburger::before,
.hamburger::after {
  content: '';
  position: absolute;
  width: 20px;
  height: 2px;
  background: var(--text-primary);
  left: 0;
}
.hamburger::before { top: -6px; }
.hamburger::after { top: 6px; }

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
  font-weight: 700;
  font-size: 18px;
  color: var(--text-primary);
}

.logo-icon {
  background: var(--primary);
  color: white;
  padding: 4px 8px;
  border-radius: 6px;
  font-size: 14px;
}

.navbar-center {
  flex: 1;
  max-width: 500px;
}

.search-bar {
  position: relative;
  display: flex;
}

.search-bar input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius) 0 0 var(--radius);
  font-size: 14px;
  outline: none;
}
.search-bar input:focus {
  border-color: var(--primary);
}

.search-btn {
  border-radius: 0 var(--radius) var(--radius) 0;
  background: var(--primary);
  color: white;
  padding: 8px 16px;
}

.search-suggestions {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: var(--bg-primary);
  border: 1px solid var(--border);
  border-radius: 0 0 var(--radius) var(--radius);
  box-shadow: var(--shadow-md);
  z-index: 10;
}

.suggestion-item {
  display: block;
  padding: 8px 12px;
  color: var(--text-primary);
  cursor: pointer;
}
.suggestion-item:hover {
  background: var(--bg-tertiary);
}

.navbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.nav-icon {
  position: relative;
  padding: 4px;
}

.badge-count {
  position: absolute;
  top: -4px;
  right: -4px;
  background: var(--danger);
  color: white;
  font-size: 10px;
  border-radius: 50%;
  width: 18px;
  height: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-menu {
  position: relative;
}

.user-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  background: none;
  padding: 4px 8px;
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  object-fit: cover;
}

.avatar-placeholder {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 14px;
}

.username {
  font-weight: 500;
  font-size: 14px;
}

.dropdown-menu {
  position: absolute;
  top: 100%;
  right: 0;
  background: var(--bg-primary);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow-md);
  min-width: 160px;
  padding: 4px 0;
  z-index: 50;
}

.dropdown-menu a {
  display: block;
  padding: 8px 16px;
  color: var(--text-primary);
  font-size: 14px;
}
.dropdown-menu a:hover {
  background: var(--bg-tertiary);
  text-decoration: none;
}

@media (max-width: 768px) {
  .menu-toggle { display: block; }
  .navbar-center { display: none; }
  .username { display: none; }
}
</style>
