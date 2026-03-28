"""Models for threads app: Thread, ThreadTag, ThreadPoll, PollOption, PollVote, ThreadSubscription."""

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class ThreadTag(models.Model):
    """Tags for categorizing threads."""

    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=60, unique=True)
    description = models.CharField(max_length=200, blank=True)
    color = models.CharField(
        max_length=7,
        default="#6B7280",
        help_text="Hex color code for display (e.g., '#3B82F6').",
    )
    usage_count = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_tags",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "threads_tag"
        ordering = ["-usage_count"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Thread(models.Model):
    """A discussion thread within a forum."""

    class ThreadStatus(models.TextChoices):
        OPEN = "open", "Open"
        CLOSED = "closed", "Closed"
        ARCHIVED = "archived", "Archived"

    forum = models.ForeignKey(
        "forums.Forum",
        on_delete=models.CASCADE,
        related_name="threads",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="threads",
    )
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True)
    content = models.TextField()
    content_html = models.TextField(
        blank=True,
        help_text="Rendered HTML content.",
    )
    status = models.CharField(
        max_length=10,
        choices=ThreadStatus.choices,
        default=ThreadStatus.OPEN,
    )
    is_pinned = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    is_hidden = models.BooleanField(default=False)
    tags = models.ManyToManyField(ThreadTag, related_name="threads", blank=True)
    view_count = models.PositiveIntegerField(default=0)
    reply_count = models.PositiveIntegerField(default=0)
    upvote_count = models.PositiveIntegerField(default=0)
    downvote_count = models.PositiveIntegerField(default=0)
    score = models.IntegerField(default=0, db_index=True)
    last_reply_at = models.DateTimeField(null=True, blank=True)
    last_reply_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="last_replies_in_threads",
    )
    trending_score = models.FloatField(
        default=0.0,
        db_index=True,
        help_text="Calculated trending score for ranking.",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "threads_thread"
        ordering = ["-is_pinned", "-created_at"]
        indexes = [
            models.Index(fields=["-trending_score", "-created_at"]),
            models.Index(fields=["forum", "-is_pinned", "-created_at"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:250]
            slug = base_slug
            counter = 1
            while Thread.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def increment_view_count(self):
        """Thread-safe view count increment."""
        Thread.objects.filter(pk=self.pk).update(view_count=models.F("view_count") + 1)

    def update_score(self):
        """Recalculate the thread score based on votes."""
        self.score = self.upvote_count - self.downvote_count
        self.save(update_fields=["score"])

    def calculate_trending_score(self):
        """Calculate a trending score using a time-decay algorithm."""
        age_hours = (timezone.now() - self.created_at).total_seconds() / 3600
        gravity = 1.8
        self.trending_score = (self.score + self.reply_count * 0.5 + self.view_count * 0.1) / (
            (age_hours + 2) ** gravity
        )
        self.save(update_fields=["trending_score"])


class ThreadPoll(models.Model):
    """An optional poll attached to a thread."""

    thread = models.OneToOneField(
        Thread,
        on_delete=models.CASCADE,
        related_name="poll",
    )
    question = models.CharField(max_length=300)
    allow_multiple = models.BooleanField(
        default=False,
        help_text="Allow users to select multiple options.",
    )
    closes_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the poll stops accepting votes.",
    )
    total_votes = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "threads_poll"

    def __str__(self):
        return f"Poll: {self.question[:60]}"

    @property
    def is_open(self):
        if self.closes_at and timezone.now() > self.closes_at:
            return False
        return self.thread.status == Thread.ThreadStatus.OPEN


class PollOption(models.Model):
    """A single option in a thread poll."""

    poll = models.ForeignKey(
        ThreadPoll,
        on_delete=models.CASCADE,
        related_name="options",
    )
    text = models.CharField(max_length=200)
    vote_count = models.PositiveIntegerField(default=0)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = "threads_polloption"
        ordering = ["order"]

    def __str__(self):
        return self.text

    @property
    def percentage(self):
        if self.poll.total_votes == 0:
            return 0.0
        return round((self.vote_count / self.poll.total_votes) * 100, 1)


class PollVote(models.Model):
    """Records a user's vote on a poll option."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="poll_votes",
    )
    option = models.ForeignKey(
        PollOption,
        on_delete=models.CASCADE,
        related_name="votes",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "threads_pollvote"
        unique_together = ["user", "option"]

    def __str__(self):
        return f"{self.user.username} -> {self.option.text}"


class ThreadSubscription(models.Model):
    """Tracks users subscribed to thread notifications."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="thread_subscriptions",
    )
    thread = models.ForeignKey(
        Thread,
        on_delete=models.CASCADE,
        related_name="subscriptions",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "threads_subscription"
        unique_together = ["user", "thread"]

    def __str__(self):
        return f"{self.user.username} subscribed to '{self.thread.title[:40]}'"
