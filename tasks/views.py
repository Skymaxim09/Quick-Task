from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from .models import Project
from .forms import ProjectForm

def create_project(request):
    form = ProjectForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            project = form.save(commit=False)
            project.project_owner = request.user
            project.save()
            form.save_m2m()
        return redirect('project_detail', pk=project.pk)
    return render(request, 'project_create.html', {'form': form})

def get_project(request, pk):
    project = get_object_or_404(
        Project.objects.select_related('project_owner'), pk=pk
    )
    usernames = project.member.values_list('username', flat=True)
    return render(request, 'project_detail.html', {'project': project, 'usernames': usernames})

