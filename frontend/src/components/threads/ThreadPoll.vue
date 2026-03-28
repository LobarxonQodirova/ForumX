<template>
  <div class="thread-poll card">
    <h3 class="poll-question">{{ poll.question }}</h3>
    <div v-if="hasVoted || !poll.is_open" class="poll-results">
      <div v-for="option in poll.options" :key="option.id" class="poll-option-result">
        <div class="option-bar">
          <div
            class="option-fill"
            :style="{ width: option.percentage + '%' }"
            :class="{ winner: isWinner(option) }"
          ></div>
          <span class="option-text">{{ option.text }}</span>
          <span class="option-pct">{{ option.percentage }}%</span>
        </div>
        <span class="option-votes">{{ option.vote_count }} votes</span>
      </div>
      <div class="poll-footer">
        <span>{{ poll.total_votes }} total votes</span>
        <span v-if="!poll.is_open" class="poll-closed">Poll closed</span>
      </div>
    </div>

    <div v-else class="poll-vote-form">
      <div v-for="option in poll.options" :key="option.id" class="poll-option">
        <label class="option-label">
          <input
            v-if="poll.allow_multiple"
            type="checkbox"
            :value="option.id"
            v-model="selectedOptions"
          />
          <input
            v-else
            type="radio"
            :value="option.id"
            v-model="selectedOption"
            name="poll-option"
          />
          <span>{{ option.text }}</span>
        </label>
      </div>
      <button
        class="btn-primary vote-submit"
        :disabled="!hasSelection || submitting"
        @click="submitVote"
      >
        {{ submitting ? 'Voting...' : 'Vote' }}
      </button>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { threadApi } from '../../api/threadApi'

export default {
  name: 'ThreadPoll',
  props: {
    poll: { type: Object, required: true },
    threadSlug: { type: String, required: true },
  },
  setup(props) {
    const selectedOption = ref(null)
    const selectedOptions = ref([])
    const submitting = ref(false)
    const hasVoted = ref(false)

    const hasSelection = computed(() =>
      props.poll.allow_multiple
        ? selectedOptions.value.length > 0
        : selectedOption.value !== null
    )

    const isWinner = (option) => {
      if (!props.poll.options.length) return false
      const maxVotes = Math.max(...props.poll.options.map((o) => o.vote_count))
      return option.vote_count === maxVotes && maxVotes > 0
    }

    const submitVote = async () => {
      submitting.value = true
      try {
        const ids = props.poll.allow_multiple
          ? selectedOptions.value
          : [selectedOption.value]
        await threadApi.votePoll(props.threadSlug, ids)
        hasVoted.value = true
      } catch (err) {
        console.error('Vote failed:', err)
      } finally {
        submitting.value = false
      }
    }

    return {
      selectedOption,
      selectedOptions,
      submitting,
      hasVoted,
      hasSelection,
      isWinner,
      submitVote,
    }
  },
}
</script>

<style scoped>
.thread-poll {
  padding: 20px;
  margin: 16px 0;
  background: var(--bg-tertiary);
}

.poll-question {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
}

.poll-option {
  margin-bottom: 8px;
}

.option-label {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  background: var(--bg-primary);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  cursor: pointer;
  font-size: 14px;
}
.option-label:hover {
  border-color: var(--primary);
}

.poll-option-result {
  margin-bottom: 8px;
}

.option-bar {
  position: relative;
  background: var(--bg-primary);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 10px 12px;
  overflow: hidden;
}

.option-fill {
  position: absolute;
  top: 0;
  left: 0;
  bottom: 0;
  background: #dbeafe;
  transition: width 0.5s ease;
}

.option-fill.winner {
  background: #bbf7d0;
}

.option-text {
  position: relative;
  z-index: 1;
  font-size: 14px;
}

.option-pct {
  position: relative;
  z-index: 1;
  float: right;
  font-weight: 600;
  font-size: 14px;
}

.option-votes {
  font-size: 12px;
  color: var(--text-muted);
  margin-left: 12px;
}

.poll-footer {
  display: flex;
  justify-content: space-between;
  margin-top: 12px;
  font-size: 13px;
  color: var(--text-muted);
}

.poll-closed {
  color: var(--danger);
  font-weight: 500;
}

.vote-submit {
  margin-top: 12px;
}
</style>
