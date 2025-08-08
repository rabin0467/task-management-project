from django.shortcuts import render,redirect, get_object_or_404
from django.http import HttpResponse
from tasks.forms import TaskForm,TaskModelForm, TaskDetailModelForm
from tasks.models import  Task, TaskDetail,Project
from datetime import date
from django.db.models import Q, Count, Avg, Sum, Min, Max
from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from django.contrib.auth.decorators import login_required, user_passes_test, permission_required
from users.views import is_admin, admin_dashboard
from django.views import View
from django.utils.decorators import method_decorator
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.views.generic.base import ContextMixin
from django.views.generic import ListView, DetailView, UpdateView, TemplateView, DeleteView

# Class based views:
class Greetings(View):
    greetings = 'Hello everyone'

    def get(self, request):
        return HttpResponse(self.greetings)
    
#reusable of class base view:
class HiGreetings(Greetings):
    greetings = 'Hello Everyone reused'



def is_manager(user):
    print('checking manager', user.username)
    print(user.groups.all())
    return (user.groups.filter(name='Admin').exists() or
            user.groups.filter(name='Manager').exists()
            
    )


def is_employee(user):
    return user.groups.filter(name='Employee').exists()


@user_passes_test(is_manager, login_url='no-permission')
def manager_dashboard(request):

    type = request.GET.get('type', 'all')


    counts = Task.objects.aggregate(
        total= Count('id'),
        completed = Count('id', filter=Q(status="COMPLETED")),
        in_progress = Count('id', filter=Q(status="IN_PROGRESS")),
        pending= Count('id', filter=Q(status="PENDING"))
    )
    base_query = Task.objects.select_related('details').prefetch_related('assigned_to')
    if type == 'completed':
        tasks = base_query.filter(status="COMPLETED")
    elif type == 'in-progress':
        tasks = base_query.filter(status="IN_PROGRESS")
    elif type == 'pending':
        tasks = base_query.filter(status="PENDING")
    elif type == 'all':
        tasks = base_query.all()
    
    context={
        "tasks": tasks,
        "counts": counts
    }

    return render (request, "dashboard/manager_dashboard.html", context)

@method_decorator(user_passes_test(is_manager, login_url='no-permission'), name= 'dispatch')
class ManagerDashboardView(ListView):
    model = Task
    context_object_name = 'tasks'
    template_name = 'dashboard/manager_dashboard.html'

    def get_queryset(self):
        type = self.request.GET.get('type', 'all')
        base_query = Task.objects.select_related('details').prefetch_related('assigned_to')
        if type == 'completed':
            tasks = base_query.filter(status = "COMPLETED")
        elif type == 'in-progress':
            tasks = base_query.filter(status="IN_PROGRESS")
        elif type == 'pending':
            tasks = base_query.filter(status="PENDING")
        elif type == 'all':
            tasks = base_query.all()

    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)
        context['counts'] = Task.objects.aggregate(
            total= Count('id'),
            completed = Count('id', filter=Q(status="COMPLETED")),
            in_progress = Count('id', filter=Q(status="IN_PROGRESS")),
            pending= Count('id', filter=Q(status="PENDING"))
        )
        return context  


@method_decorator(user_passes_test(is_manager, login_url='no-permission'), name= 'dispatch')
def employee_dashboard(request):
    return render (request, "dashboard/user_dashboard.html")


@method_decorator(user_passes_test(is_employee, login_url='no-permission'), name='dispatch')
class EmployeeDashboardView(TemplateView):
    template_name = 'dashboard/user_dashboard.html'



@login_required
@permission_required("tasks.add_task", login_url='no-permission')
def create_task(request):
    # employees = Employee.objects.all()
    task_form = TaskModelForm()       #for GET
    task_detail_form = TaskDetailModelForm()

    if request.method == "POST":
        task_form= TaskModelForm(request.POST,)  
        task_detail_form = TaskDetailModelForm(request.POST,  request.FILES)
        if task_form.is_valid() and task_detail_form.is_valid():
            """Django Model Form data"""
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save() 
            messages.success(request,'Task Created Succesfully')
            return redirect('create-task')
    context = {"task_form" : task_form, "task_detail_form": task_detail_form}
    return render(request, "task_form.html", context)

# variable for list of decorators:
create_decorators = [login_required, permission_required("task.add_task", login_url="no-permission")]


# create_task with class base view:
@method_decorator(user_passes_test(is_manager, login_url='no-permission'), name= 'dispatch')
class CreateTask(ContextMixin, LoginRequiredMixin, PermissionRequiredMixin, View):
    """ for creating task with CBV """
    permission_required= 'task.add_task'
    login_url =  'sign-in'
    template_name = 'task_form.html'
    """
    MRO:
    0. Create Task
    1. LoginRequiredMixin
    2. PermissionRequiredMixin
    """

    def get_context_data(self, **kwargs): #-> dict[str, Any]
        context = super().get_context_data(**kwargs)
        context["task_form"] = kwargs.get('task_form', TaskModelForm())
        context["task_detail_form"] = kwargs.get('task_detail_form', TaskDetailModelForm())
        return context
    
    

    def get(self, request, *args, **kwargs):
        context = self.get_context_data()
        return render(request, self.template_name, context)
    
    def post(self, request, *args, **kwargs):
        task_form = TaskModelForm(request.POST)
        task_detail_form = TaskDetailModelForm(request.POST, request.FILES)
        if task_form.is_valid() and task_detail_form.is_valid():
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save() 
            messages.success(request,'Task Created Succesfully')
            context = self.get_context_data(task_form = task_form, task_detail_form = task_detail_form)
        return render(request, self.template_name, context)


@login_required
@permission_required("tasks.change_task", login_url='no-permission')
def update_task(request, id):
    task = Task.objects.get(id=id) 
    task_form = TaskModelForm(instance=task)       #for GET
    task_detail_form = TaskDetailModelForm()

    if task.details:
        task_detail_form = TaskDetailModelForm(instance=task.details)

    if request.method == "POST":
        task_form= TaskModelForm(request.POST, instance=task)
        task_detail_form = TaskDetailModelForm(request.POST, instance=task.details)
        if task_form.is_valid() and task_detail_form.is_valid():
            """Django Model Form data"""
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save() 
            messages.success(request,'Task Upadated Succesfully')
            return redirect('update-task', id)
        
    context = {"task_form" : task_form, "task_detail_form": task_detail_form}
    return render(request, "task_form.html", context)


# Update task er CBV:
@method_decorator(user_passes_test(is_manager, login_url='no-permission'), name= 'dispatch')
class UpdateTask(UpdateView):
    model = Task
    form_class = TaskModelForm
    template_name = 'task_form.html'
    pk_url_kwarg = 'id'

    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)
        context['task_form'] = self.get_form()
        print(context)

        if hasattr(self.object, 'details') and self.object.details:
            context['task_detail_form'] = TaskDetailModelForm(instance = self.object.details)
        else:
            context['task_detail_form'] = TaskDetailModelForm()
            
        return context
    
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        task_form = TaskModelForm(request.POST, instance = self.object)
        task_detail_form = TaskDetailModelForm(request.POST, request.FILES, instance=getattr(self.object, 'details', None))

        if task_form.is_valid() and task_detail_form.is_valid():
            task= task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save()

            messages.success(request, 'Task updated successfully')
            return redirect('update-task', self.object.id)
        return redirect('update-task', self.object.id)                                                                                                                                                                                                                                                                                                                                                                                                                          
        

@login_required
@permission_required("tasks.delete_task", login_url='no-permission')
def delete_task(request, id):
    if request.method == 'POST':
        task = Task.objects.get(id=id)
        task.delete()
        messages.success(request, 'Task Deleted Successfully')
        return redirect('manager-dashboard')
    else:
        messages.error(request, 'Something went wrong')
        return redirect('manager-dashboard')

@method_decorator(permission_required("tasks.delete_task", login_url='no-permission'), name='dispatch')
class DeleteTaskView(DeleteView):

    def post(self, request, id):
        task = Task.objects.get(id=id)
        task.delete()
        messages.success(request, 'Task Deleted Successfully')
        return redirect('manager-dashboard')
    
    def get(self, request, id):
        messages.error(request, 'Something went wrong')
        return redirect('manager-dashboard')    
    


    
    

@login_required
@permission_required("tasks.view_task", login_url='no-permission')
def view_task(request):
    tasks = Task.objects.select_related('project').all()  #--> only task theke project k access kora jabe.
    # annotate:
    projects = Project.objects.annotate(num_task=Count('task')).order_by('num_task')
    return render(request, "show_task.html", {"projects": projects})

# view_task er CBV's:
view_project_decorators = [login_required, permission_required("projects.view_project", login_url="no-permission")]

@method_decorator(view_project_decorators, name='dispatch') 
class ViewProject(ListView):
    model = Project
    context_object_name = 'projects'
    template_name = 'show_task.html'

    # Method overwrite:
    def get_queryset(self):
        queryset = Project.objects.annotate(num_task=Count('task')).order_by('num_task')
        return queryset

@login_required
@permission_required("tasks.view_task", login_url='no-permission')
def task_details(request, task_id):
    task = Task.objects.get(id=task_id)
    status_choices = Task.STATUS_CHOICES

    if request.method == 'POST':
        selected_status = request.POST.get('task_status')
        print(selected_status)
        task.status = selected_status
        task.save()
        return redirect('task-details', task.id)
    
    return render(request, 'task_details.html', {'task':task, 'status_choices': status_choices})

#Task Details er CBV:
view_task_decorators = [login_required, permission_required("tasks.view_task", login_url="no-permission")]

@method_decorator(view_task_decorators, name='dispatch') 
class TaskDetail(DetailView):
    model = Task
    template_name = 'task_details.html'
    context_object_name = 'task'
    pk_url_kwarg = 'task_id' #--> default 'pk' ke change kore 'task_id' korlam.

    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)
        context['status_choices'] = Task.STATUS_CHOICES
        return context
    def post(self, request, *args, **kwargs):
        task = self.get_object()
        seleted_status = request.POST.get('task_status')
        task.status = seleted_status
        task.save()
        return redirect('task-details', task.id)


@login_required
def dashboard(request):
    if is_admin(request.user):
        return redirect('admin-dashboard')
    elif is_employee(request.user):
        return redirect('user-dashboard')
    elif is_manager(request.user):
        return redirect('manager-dashboard')
    
    return redirect('no-permission')


