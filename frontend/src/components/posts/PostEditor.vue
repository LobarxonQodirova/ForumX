<template>
  <div class="post-editor card">
    <h3 v-if="editingPost">Edit Post</h3>
    <h3 v-else-if="replyToPost">Replying to {{ replyToPost.author_username }}</h3>
    <h3 v-else>Post a Reply</h3>

    <div class="editor-toolbar">
      <button type="button" title="Bold" @click="insertFormat('**', '**')">B</button>
      <button type="button" title="Italic" @click="insertFormat('*', '*')"><em>I</em></button>
      <button type="button" title="Code" @click="insertFormat('`', '`')">Code</button>
      <button type="button" title="Link" @click="insertFormat('[', '](url)')">Link</button>
      <button type="button" title="Quote" @click="insertFormat('> ', '')">Quote</button>
      <button type="button" title="List" @click="insertFormat('- ', '')">List</button>
    </div>

    <textarea
      ref="editorTextarea"
      v-model="content"
      :placeholder="placeholder"
      rows="6"
      @keydown.ctrl.enter="submit"
    ></textarea>

    <div v-if="editingPost" class="edit-reason-row">
      <input
        v-model="editReason"
        type="text"
        placeholder="Edit reason (optional)"
        maxlength="255"
      />
    </div>

    <div class="editor-footer">
      <span class="hint">Ctrl+Enter to submit. Markdown supported.</span>
      <div class="editor-actions">
        <button v-if="replyToPost || editingPost" class="btn-secondary" @click="cancel">
          Cancel
        </button>
        <button class="btn-primary" :disabled="!content.trim() || submitting" @click="submit">
          {{ submitting ? 'Submitting...' : submitLabel }}
        </button>
      </div>
    </div>

    <div v-if="error" class="error-message">{{ error }}</div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { postApi } from '../../api/postApi'

export default {
  name: 'PostEditor',
  props: {
    threadId: { type: Number, required: true },
    replyToPost: { type: Object, default: null },
    editingPost: { type: Object, default: null },
  },
  emits: ['posted', 'cancel'],
  setup(props, { emit }) {
    const editorTextarea = ref(null)
    const content = ref(props.editingPost ? props.editingPost.content : '')
    const editReason = ref('')
    const submitting = ref(false)
    const error = ref('')

    const placeholder = computed(() =>
      props.replyToPost
        ? `Reply to ${props.replyToPost.author_username}...`
        : 'Write your reply...'
    )

    const submitLabel = computed(() =>
      props.editingPost ? 'Save Changes' : 'Post Reply'
    )

    const insertFormat = (before, after) => {
      const textarea = editorTextarea.value
      if (!textarea) return

      const start = textarea.selectionStart
      const end = textarea.selectionEnd
      const selected = content.value.substring(start, end)
      const replacement = before + (selected || 'text') + after

      content.value =
        content.value.substring(0, start) +
        replacement +
        content.value.substring(end)

      const cursorPos = start + before.length + (selected ? selected.length : 4)
      textarea.focus()
      setTimeout(() => {
        textarea.setSelectionRange(cursorPos, cursorPos)
      }, 0)
    }

    const submit = async () => {
      if (!content.value.trim()) return
      submitting.value = true
      error.value = ''

      try {
        if (props.editingPost) {
          await postApi.updatePost(props.editingPost.id, {
            content: content.value,
            edit_reason: editReason.value,
          })
        } else {
          await postApi.createPost({
            thread: props.threadId,
            parent: props.replyToPost ? props.replyToPost.id : null,
            content: content.value,
          })
        }
        content.value = ''
        editReason.value = ''
        emit('posted')
      } catch (err) {
        error.value =
          err.response?.data?.detail ||
          Object.values(err.response?.data || {}).flat().join(' ') ||
          'Failed to submit post.'
      } finally {
        submitting.value = false
      }
    }

    const cancel = () => {
      content.value = ''
      emit('cancel')
    }

    return {
      editorTextarea,
      content,
      editReason,
      submitting,
      error,
      placeholder,
      submitLabel,
      insertFormat,
      submit,
      cancel,
    }
  },
}
</script>

<style scoped>
.post-editor {
  padding: 16px;
  margin-top: 16px;
}

h3 {
  font-size: 16px;
  margin-bottom: 12px;
}

.editor-toolbar {
  display: flex;
  gap: 4px;
  margin-bottom: 8px;
  padding: 6px;
  background: var(--bg-tertiary);
  border-radius: var(--radius) var(--radius) 0 0;
}

.editor-toolbar button {
  padding: 4px 10px;
  background: var(--bg-primary);
  border: 1px solid var(--border);
  font-size: 13px;
  border-radius: 4px;
}
.editor-toolbar button:hover {
  background: var(--border);
}

textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid var(--border);
  border-radius: 0 0 var(--radius) var(--radius);
  font-size: 14px;
  font-family: inherit;
  resize: vertical;
  min-height: 120px;
}
textarea:focus {
  border-color: var(--primary);
  outline: none;
}

.edit-reason-row {
  margin-top: 8px;
}

.edit-reason-row input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  font-size: 13px;
}

.editor-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
}

.hint {
  font-size: 12px;
  color: var(--text-muted);
}

.editor-actions {
  display: flex;
  gap: 8px;
}

.error-message {
  margin-top: 8px;
  padding: 8px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius);
  color: var(--danger);
  font-size: 13px;
}
</style>
