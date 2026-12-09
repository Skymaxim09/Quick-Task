from django import forms 
from .models import Project

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'description', 'due_date']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Tên dự án'}),
            'description': forms.Textarea(attrs={'placeholder': 'Mô tả dự án'}),
            'due_date': forms.DateInput(attrs={'type': 'date'})
        }