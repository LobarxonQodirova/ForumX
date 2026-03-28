<template>
  <div class="post-reactions">
    <span class="reaction-summary">
      <span v-if="post.upvote_count" class="reaction-count up">
        &#9650; {{ post.upvote_count }}
      </span>
      <span v-if="post.downvote_count" class="reaction-count down">
        &#9660; {{ post.downvote_count }}
      </span>
    </span>
  </div>
</template>

<script>
export default {
  name: 'PostReactions',
  props: {
    post: { type: Object, required: true },
  },
}
</script>

<style scoped>
.post-reactions {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 6px;
}

.reaction-summary {
  display: flex;
  gap: 10px;
  font-size: 12px;
}

.reaction-count {
  display: flex;
  align-items: center;
  gap: 3px;
}

.reaction-count.up {
  color: var(--success);
}

.reaction-count.down {
  color: var(--danger);
}
</style>
