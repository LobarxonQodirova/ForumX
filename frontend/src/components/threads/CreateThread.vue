<template>
  <div class="create-thread card">
    <h2>Create New Thread</h2>
    <form @submit.prevent="submitThread">
      <div class="form-group">
        <label for="forum">Forum</label>
        <select id="forum" v-model="form.forum" required>
          <option value="" disabled>Select a forum</option>
          <option v-for="forum in forums" :key="forum.id" :value="forum.id">
            {{ forum.name }}
          </option>
        </select>
      </div>

      <div class="form-group">
        <label for="title">Title</label>
        <input
          id="title"
          v-model="form.title"
          type="text"
          placeholder="Enter a descriptive title"
          maxlength="255"
          required
        />
        <span class="char-count">{{ form.title.length }}/255</span>
      </div>

      <div class="form-group">
        <label for="content">Content</label>
        <textarea
          id="content"
          v-model="form.content"
          placeholder="Write your post content here... Markdown and BBCode are supported."
          rows="10"
          required
        ></textarea>
      </div>

      <div class="form-group">
        <label>Tags</label>
        <div class="tag-selector">
          <div class="selected-tags">
            <span
              v-for="tag in selectedTags"
              :key="tag.id"
              class="tag-chip removable"
              @click="removeTag(tag)"
            >
              {{ tag.name }} &times;
            </span>
          </div>
          <input
            v-model="tagSearch"
            type="text"
            placeholder="Search tags..."
            @input="searchTags"
          />
          <ul v-if="tagResults.length" class="tag-dropdown">
            <li
              v-for="tag in tagResults"
              :key="tag.id"
              @click="addTag(tag)"
            >
              {{ tag.name }}
            </li>
          </ul>
        </div>
      </div>

      <div class="form-group">
        <label class="checkbox-label">
          <input v-model="showPoll" type="checkbox" />
          Add a poll
        </label>
      </div>

      <div v-if="showPoll" class="poll-form">
        <div class="form-group">
          <label for="poll-question">Poll Question</label>
          <input
            id="poll-question"
            v-model="poll.question"
            type="text"
            placeholder="What would you like to ask?"
            maxlength="300"
          />
        </div>
        <div class="form-group">
          <label>Options</label>
          <div v-for="(option, idx) in poll.options" :key="idx" class="poll-option-row">
            <input
              v-model="poll.options[idx]"
              type="text"
              :placeholder="`Option ${idx + 1}`"
              maxlength="200"
            />
            <button
              v-if="poll.options.length > 2"
              type="button"
              class="remove-option"
              @click="poll.options.splice(idx, 1)"
            >
              &times;
            </button>
          </div>
          <button
            v-if="poll.options.length < 10"
            type="button"
            class="btn-secondary add-option"
            @click="poll.options.push('')"
          >
            + Add Option
          </button>
        </div>
        <label class="checkbox-label">
          <input v-model="poll.allow_multiple" type="checkbox" />
          Allow multiple selections
        </label>
      </div>

      <div class="form-actions">
        <button type="button" class="btn-secondary" @click="$emit('cancel')">Cancel</button>
        <button type="submit" class="btn-primary" :disabled="submitting">
          {{ submitting ? 'Posting...' : 'Create Thread' }}
        </button>
      </div>

      <div v-if="error" class="error-message">{{ error }}</div>
    </form>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { forumApi } from '../../api/forumApi'
import { threadApi } from '../../api/threadApi'

export default {
  name: 'CreateThread',
  props: {
    forumSlug: { type: String, default: null },
  },
  emits: ['cancel'],
  setup(props) {
    const store = useStore()
    const router = useRouter()
    const forums = ref([])
    const submitting = ref(false)
    const error = ref('')
    const showPoll = ref(false)
    const tagSearch = ref('')
    const tagResults = ref([])
    const selectedTags = ref([])

    const form = reactive({
      forum: '',
      title: '',
      content: '',
    })

    const poll = reactive({
      question: '',
      options: ['', ''],
      allow_multiple: false,
    })

    onMounted(async () => {
      try {
        const res = await forumApi.getForums()
        forums.value = res.data.results || res.data || []
        if (props.forumSlug) {
          const match = forums.value.find((f) => f.slug === props.forumSlug)
          if (match) form.forum = match.id
        }
      } catch {
        error.value = 'Failed to load forums.'
      }
    })

    const searchTags = async () => {
      if (tagSearch.value.length < 1) {
        tagResults.value = []
        return
      }
      try {
        const res = await threadApi.getTags({ search: tagSearch.value })
        const data = res.data.results || res.data || []
        tagResults.value = data.filter(
          (t) => !selectedTags.value.find((s) => s.id === t.id)
        )
      } catch {
        tagResults.value = []
      }
    }

    const addTag = (tag) => {
      if (!selectedTags.value.find((t) => t.id === tag.id)) {
        selectedTags.value.push(tag)
      }
      tagSearch.value = ''
      tagResults.value = []
    }

    const removeTag = (tag) => {
      selectedTags.value = selectedTags.value.filter((t) => t.id !== tag.id)
    }

    const submitThread = async () => {
      submitting.value = true
      error.value = ''

      try {
        const payload = {
          forum: form.forum,
          title: form.title,
          content: form.content,
          tag_ids: selectedTags.value.map((t) => t.id),
        }

        if (showPoll.value && poll.question) {
          payload.poll = {
            question: poll.question,
            options: poll.options.filter((o) => o.trim()),
            allow_multiple: poll.allow_multiple,
          }
        }

        const result = await store.dispatch('threads/createThread', payload)
        router.push(`/threads/${result.slug}`)
      } catch (err) {
        error.value =
          err.response?.data?.detail ||
          Object.values(err.response?.data || {}).flat().join(' ') ||
          'Failed to create thread.'
      } finally {
        submitting.value = false
      }
    }

    return {
      forums,
      form,
      poll,
      submitting,
      error,
      showPoll,
      tagSearch,
      tagResults,
      selectedTags,
      searchTags,
      addTag,
      removeTag,
      submitThread,
    }
  },
}
</script>

<style scoped>
.create-thread {
  padding: 24px;
}

h2 {
  margin-bottom: 20px;
  font-size: 20px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 6px;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  font-size: 14px;
  font-family: inherit;
}

.form-group textarea {
  resize: vertical;
  min-height: 200px;
}

.char-count {
  display: block;
  text-align: right;
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

.tag-selector {
  position: relative;
}

.selected-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-bottom: 6px;
}

.tag-chip.removable {
  cursor: pointer;
  padding: 4px 10px;
  border-radius: 14px;
  font-size: 12px;
  background: var(--primary);
  color: white;
}

.tag-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: var(--bg-primary);
  border: 1px solid var(--border);
  border-radius: 0 0 var(--radius) var(--radius);
  list-style: none;
  z-index: 10;
  max-height: 150px;
  overflow-y: auto;
}

.tag-dropdown li {
  padding: 8px 12px;
  cursor: pointer;
  font-size: 13px;
}
.tag-dropdown li:hover {
  background: var(--bg-tertiary);
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  cursor: pointer;
}

.poll-form {
  background: var(--bg-tertiary);
  padding: 16px;
  border-radius: var(--radius);
  margin-bottom: 16px;
}

.poll-option-row {
  display: flex;
  gap: 8px;
  margin-bottom: 6px;
}

.remove-option {
  background: var(--danger);
  color: white;
  width: 32px;
  flex-shrink: 0;
}

.add-option {
  margin-top: 6px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
}

.error-message {
  margin-top: 12px;
  padding: 10px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius);
  color: var(--danger);
  font-size: 14px;
}
</style>
