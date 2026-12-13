from django.db import models
from django.conf import settings
from django.utils import timezone
from auths.utils import get_deleted_user

class ProjectQuerySet(models.QuerySet):
    def overdue(self):
        return self.filter(
            due_date__lt=timezone.localdate()
        ).exclude(status__in=self.model.CLOSED_STATUSES)

class Project(models.Model):
    class StatusChoice(models.TextChoices):
        TODO = 'todo', 'Todo'
        DOING = 'doing', 'Doing'
        FINISHED = 'finished', 'Finished'
        CLOSED = 'closed', 'Closed'
        
    CLOSED_STATUSES = [StatusChoice.FINISHED, StatusChoice.CLOSED]
        
    project_owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET(get_deleted_user), related_name='created_projects', verbose_name='Owner dự án'
    )
    member = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through='ProjectMember', related_name='joined_projects', verbose_name='Thành viên dự án'
    )
    title = models.CharField(
        max_length=150, default='Untitled', verbose_name='Tên dự án'
    )
    description = models.TextField(
        null=True, blank=True, verbose_name='Mô tả dự án'
    )
    status = models.CharField(
        max_length=10, choices=StatusChoice.choices, default=StatusChoice.TODO, verbose_name='Trạng thái'
    )
    due_date = models.DateField(
        verbose_name='Ngày đến hạn'
    )
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name='Ngày tạo dự án'
    )    
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name='Ngày cập nhật dự án'
    )
    
    @property
    def is_overdue(self):
        return (
            self.due_date is not None
            and self.due_date < timezone.localdate()
            and self.status not in self.CLOSED_STATUSES
        )
    
    def __str__(self):
        return f'{self.title} - {self.status}'
    # @property
    # def get_progress(self):
    #     pass
    
class ProjectMember(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='projects', verbose_name='Người tham gia'
    )
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name='members', verbose_name='Dự án tham gia'
    )
    joined_at = models.DateTimeField(
        auto_now_add=True, verbose_name='Ngày tham gia'
    )
    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'project'], name='unique_project_member'
            )
        ]
        
    def __str__(self):
        return f'{self.user.email} - id project {self.project.id}'
        
class TaskQuerySet(models.QuerySet):
    def overdue(self):
        return self.filter(
            due_date__lt=timezone.localdate()
        ).exclude(status__in=self.model.CLOSED_STATUSES)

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
        
    CLOSED_STATUSES = [StatusChoice.COMPLETED, StatusChoice.CANCELLED]
    
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET(get_deleted_user),
        related_name='created_tasks'
    )
    project = models.ForeignKey(
        Project,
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
    due_date = models.DateField(
        verbose_name='Ngày đến hạn'
    )
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name='Ngày tạo tác vụ'
    )
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name='Ngày cập nhật'
    )
    
    objects = TaskQuerySet.as_manager()
    
    @property
    def is_overdue(self):
        return (
            self.due_date is not None
            and self.due_date < timezone.localdate()
            and self.status not in self.CLOSED_STATUSES
        )
    
    def __str__(self):
        return self.title