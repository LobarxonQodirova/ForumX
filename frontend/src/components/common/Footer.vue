<template>
  <footer class="app-footer">
    <div class="footer-inner">
      <div class="footer-left">
        <span class="footer-brand">ForumX</span>
        <span class="footer-copy">&copy; {{ currentYear }} Community Discussion Platform</span>
      </div>
      <div class="footer-right">
        <a href="/api/docs/" target="_blank">API Docs</a>
        <a href="#">Terms</a>
        <a href="#">Privacy</a>
        <a href="#">Contact</a>
      </div>
    </div>
  </footer>
</template>

<script>
export default {
  name: 'AppFooter',
  computed: {
    currentYear() {
      return new Date().getFullYear()
    },
  },
}
</script>

<style scoped>
.app-footer {
  background: var(--bg-primary);
  border-top: 1px solid var(--border);
  padding: 20px 0;
  margin-top: 40px;
}

.footer-inner {
  max-width: var(--max-width);
  margin: 0 auto;
  padding: 0 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.footer-brand {
  font-weight: 700;
  color: var(--primary);
  margin-right: 8px;
}

.footer-copy {
  color: var(--text-muted);
  font-size: 13px;
}

.footer-right {
  display: flex;
  gap: 20px;
}

.footer-right a {
  color: var(--text-secondary);
  font-size: 13px;
}
.footer-right a:hover {
  color: var(--primary);
}

@media (max-width: 768px) {
  .footer-inner {
    flex-direction: column;
    text-align: center;
  }
}
</style>
