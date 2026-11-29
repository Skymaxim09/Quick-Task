from django.db import models
from django.conf import settings

class Task(models.Model):
    class StatusChoice(models.TextChoices):
        PENDING = 'pending', 'Pending'
        IN_PROGRESS = 'in progress', 'In Progress'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    class PriorityChoice(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tasks'
    )

    title = models.CharField(
        max_length=100, default="Untitled", verbose_name='Tên tác vụ'
    )
    description = models.TextField(
        max_length=500, blank=True, null=True, verbose_name='Mô tả'
    )
    status = models.CharField(
        max_length=20, choices=StatusChoice.choices, default=StatusChoice.PENDING, verbose_name='Trạng thái'
    )
    priority = models.CharField(
        max_length=20, choices=PriorityChoice.choices, default=PriorityChoice.MEDIUM, verbose_name='Độ ưu tiên'
    )
    due_date = models.DateTimeField(
        verbose_name='Ngày đến hạn'
    )
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name='Ngày tạo tác vụ'
    )
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name='Ngày cập nhật'
    )
    is_overdue = models.BooleanField(
        default=False, verbose_name='Quá hạn'
    )
    
    def __str__(self):
        return self.title