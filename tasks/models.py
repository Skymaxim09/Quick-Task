from django.db import models
from django.conf import settings
from django.contrib.auth import get_user_model

def get_deleted_user():
    User = get_user_model()
    user, _ = User.objects.get_or_create(
        username='deleted_user', email='deleteduser@example.com'
    )
    return user

class Project(models.Model):
    class StatusChoice(models.TextChoices):
        TODO = 'todo', 'Todo'
        DOING = 'doing', 'Doing'
        FINISHED = 'finished', 'Finished'
        CLOSED = 'closed', 'Closed'
        
    project_owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET(get_deleted_user()), related_name='projects', verbose_name='Owner dự án'
    )
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through='ProjectMember', related_name='projects', verbose_name='Thành viên dự án'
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
    is_overdue = models.BooleanField(
        editable=False, default=False, verbose_name='Quá hạn'
    )
    
    @property
    def get_progress(self):
        pass
    
class ProjectMember(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET(get_deleted_user()), related_name='projects', verbose_name='Người tham gia'
    )
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name='members', verbose_name='Dự án tham gia'
    )
    joined_at = models.DateTimeField(
        auto_now_add=True, verbose_name='Ngày tham gia'
    )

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

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET(get_deleted_user()),
        related_name='tasks'
    )
    project = models.ForeignKey(
        Project,
        on_delete=models.SET(get_deleted_user()),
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