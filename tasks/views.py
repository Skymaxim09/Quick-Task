from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction, DatabaseError, OperationalError
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils.dateparse import parse_date
from .models import Project, ProjectMember
from .forms import ProjectForm

import logging

logger = logging.getLogger(__name__)

@login_required
def create_project(request):
    form = ProjectForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        project = form.save(commit=False)
        project.project_owner = request.user
        try: 
            with transaction.atomic():
                project.save()
                ProjectMember.objects.create(project=project, user=request.user)
            messages.success(request, 'Tạo dự án thành công.')
            return redirect('project_detail', pk=project.pk)
        except DatabaseError:
            logger.exception('Lỗi khi tạo project.')
            form.add_error(None, 'Đã có lỗi xảy ra, vui lòng thử lại.')
    return render(request, 'project/project_create.html', {'form': form})

@login_required
def get_project(request, pk):
    project = get_object_or_404(
        Project.objects.select_related('project_owner'), 
        Q(project_owner=request.user) | Q(member=request.user),
        pk=pk
    )
    usernames = project.member.values_list('username', flat=True)
    return render(request, 'project/project_detail.html', {
        'project': project, 'usernames': usernames
    })

# Project_list

SORT_OPTIONS = {
    'due': ('due_date', 'title'),
    'name_asc': ('title',),
    'name_desc': ('-title',),
}

def _parse_date(value):
    try:
        return parse_date(value)
    except ValueError:
        return None

@login_required
def get_project_list(request):
    projects = (
        Project.objects
        .filter(Q(project_owner=request.user) | Q(member=request.user))
        .select_related('project_owner')
        .distinct()
    )

    q = request.GET.get('q', '').strip()
    due_from = _parse_date(request.GET.get('due_from', ''))
    due_to = _parse_date(request.GET.get('due_to', ''))
    selected_statuses = [s for s in request.GET.getlist('status') if s in Project.StatusChoice.values]
    sort = request.GET.get('sort', 'due')
    if sort not in SORT_OPTIONS:
        sort = 'due'

    if q:
        projects = projects.filter(title__icontains=q)
    if due_from:
        projects = projects.filter(due_date__gte=due_from)
    if due_to:
        projects = projects.filter(due_date__lte=due_to)
    if selected_statuses:
        projects = projects.filter(status__in=selected_statuses)
    projects = projects.order_by(*SORT_OPTIONS[sort])

    return render(request, 'project/project_list.html', {
        'projects': projects,
        'q': q,
        'due_from': due_from.isoformat() if due_from else '',
        'due_to': due_to.isoformat() if due_to else '',
        'selected_statuses': selected_statuses,
        'sort': sort,
        'filter_count': bool(due_from) + bool(due_to) + len(selected_statuses),
    })

# Project_update

@login_required
def update_project(request, pk):
    if request.method == 'POST':
        try:
            with transaction.atomic():
                project = get_object_or_404(
                    Project.objects.select_for_update(nowait=True),
                    pk=pk, project_owner=request.user
                )
                form = ProjectForm(request.POST, instance=project)
                
                if not form.is_valid():
                    return render(request, 'project/project_update.html', {'form': form})
                
                if form.has_changed():
                    project.save(update_fields=form.changed_data)
                    messages.success(request, 'Chỉnh sửa dự án thành công.')
                return redirect('project_detail', pk=pk)
        except OperationalError:
            logger.warning('Nhiều request chỉnh sửa project %s cùng lúc.', pk)
            messages.warning(request, 'Dự án đang được chỉnh sửa, vui lòng chờ và thử lại')
            return redirect('project_update', pk=pk)
        except DatabaseError:
            logger.exception('Lỗi khi chỉnh sửa project %s.', pk)
            messages.error(request, 'Hệ thống đang bận hoặc có lỗi lúc lưu.')
            return redirect('project_update', pk=pk)
    project = get_object_or_404(Project, pk=pk, project_owner=request.user)
    form = ProjectForm(instance=project)
    return render(request, 'project/project_update.html', {'form': form})
        
    # project = get_object_or_404(
    #     Project, pk=pk, project_owner=request.user
    # )
    # form = ProjectForm(request.POST or None, instance=project)
    # if request.method == 'POST' and form.is_valid():
    #     try:
    #         if form.has_changed():
    #             project.save(update_fields=form.changed_data)
    #             messages.success(request, 'Chỉnh sửa dự án thành công.')
    #         return redirect('project_detail', pk=pk)
    #     except DatabaseError:
    #         logger.exception('Lỗi khi sửa project.')
    #         form.add_error(None, 'Hệ thống đang bận, vui lòng chờ và thử lại sau.')
    # return render(request, 'project/project_update.html', {'form': form})

@login_required
@require_POST
def delete_project(request, pk):
    project = get_object_or_404(Project, pk=pk, project_owner=request.user)
    try:
        project.delete()
    except DatabaseError:
        logger.exception('Lỗi khi xóa project.')
        messages.error('Xóa dự án thất bại.')
        return redirect('project_detail', pk=pk)
    
    messages.success('Xóa dự án thành công.')
    return redirect('project/project_list')
