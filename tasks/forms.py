from django import forms 
from django.contrib.auth import get_user_model
from .models import Project, ProjectMember, Task

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'description', 'due_date']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Tên dự án'}),
            'description': forms.Textarea(attrs={'placeholder': 'Mô tả dự án'}),
            'due_date': forms.DateInput(attrs={'type': 'date'})
        }
        
class ProjectStatusForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['status'] # It auto have a dropdown for choice in front-end
        
class ProjectAddMemberForm(forms.ModelForm):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'placeholder': 'Nhập email của user'})
    ) # ProjectMember doesn't have email field
    
    class Meta:
        model = ProjectMember
        fields = []
    
    # Overwrite ModelForm's init because this form has 2 instance
    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.project = project
    
    def clean_email(self):
        User = get_user_model()
        
        email = self.cleaned_data['email'] # Clean data: email
        project = self.instance.project
        user = User.objects.filter(email__iexact=email).first()
        
        # Raise errors
        if user is None:
            raise forms.ValidationError('Không tìm thấy người dùng.')
        if project.project_owner_id == user.pk:
            raise forms.ValidationError('Đây là owner dự án.')
        if project.members.filter(user=user).exists():
            raise forms.ValidationError('Người dùng đã là thành viên.')
        
        self.instance.user = user
        return email # Return for save()
        
class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'due_date']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Tên tác vụ'}),
            'description': forms.Textarea(attrs={'placeholder': 'Mô tả tác vụ'}),
            'due_date': forms.DateTimeInput(attrs={'type': 'date'})
        }
        
class TaskStatusForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['status']
        
class TaskPriorityForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['priority']
        