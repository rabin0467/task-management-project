from django.shortcuts import render,redirect
from django.http import HttpResponse
from tasks.forms import TaskForm,TaskModelForm, TaskDetailModelForm
from tasks.models import Employee, Task, TaskDetail,Project
from datetime import date
from django.db.models import Q, Count, Avg, Sum, Min, Max
from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist

# Create your views here.
def manager_dashboard(request):
    
    
    # getting task count:
    # total_task = tasks.count()
    # completed_task = Task.objects.filter(status= "COMPLETED").count()
    # in_progress_task = Task.objects.filter(status="IN_PROGRESS").count()
    # pending_task = Task.objects.filter(status="PENDING").count()

    type = request.GET.get('type', 'all')
    # print(type)

    counts = Task.objects.aggregate(
        total= Count('id'),
        completed = Count('id', filter=Q(status="COMPLETED")),
        in_progress = Count('id', filter=Q(status="IN_PROGRESS")),
        pending= Count('id', filter=Q(status="PENDING"))
    )
    # Retrieving task data:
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

def user_dashboard(request):
    return render (request, "dashboard/user_dashboard.html")

def test(request):
    return render(request, "test.html" )

def test(request):
    names = ["Mahmud", "Ahmed", "John", "Mr. x"]
    count = 0
    for name in names:
        count+=1
    context = {
        "names": names,
        "age": 23,
        "count" : count
    }
    return render(request, 'test.html', context)


def create_task(request):
    # employees = Employee.objects.all()
    task_form = TaskModelForm()       #for GET
    task_detail_form = TaskDetailModelForm()

    if request.method == "POST":
        task_form= TaskModelForm(request.POST)  
        task_detail_form = TaskDetailModelForm(request.POST)
        if task_form.is_valid() and task_detail_form.is_valid():
            """Django Model Form data"""
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save() 
            messages.success(request,'Task Created Succesfully')
            return redirect('create-task')
        
            """Django Form data"""
            # data = form.cleaned_data
            # title = data.get('title')
            # description = data.get('description')
            # due_date = data.get('due_date')
            # assign_to = data.get('assign_to')   # List [1,2]

            # task = Task.objects.create(
            #     title = title, description = description,  due_date = due_date
            # )

            # # Assign employee to tasks:
            # for emp_id in assign_to:
            #     employee = Employees.objects.get(id = emp_id)
            #     task.assign_to.add(employee)

            # return HttpResponse("Task Added succesfully")
    context = {"task_form" : task_form, "task_detail_form": task_detail_form}
    return render(request, "task_form.html", context)

def update_task(request, id):
    task = Task.objects.get(id=id) 
    task_form = TaskModelForm(instance=task)       #for GET
    task_detail_form = TaskDetailModelForm()

    # try:
    #     task_details = task.details
    # except ObjectDoesNotExist:
    #     task_detail = None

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
            return redirect('updated-task', id)
        
    context = {"task_form" : task_form, "task_detail_form": task_detail_form}
    return render(request, "task_form.html", context)

def delete_task(request, id):
    if request.method == 'POST':
        task = Task.objects.get(id=id)
        task.delete()
        messages.success(request, "Task Deleted Succesfully")
        return redirect("manager-dashboard")
    else:
        messages.success(request, "Something went wrong")
        return redirect("manager-dashboard")

def view_task(request):
    # Show the task which are completed:
    # tasks = Task.objects.filter(status="COMPLETED")
    
    #show the task which due date is today:
    # tasks = Task.objects.filter(due_date=date.today())

    #show the task which priority is not low:
    # tasks = TaskDetail.objects.exclude(priority='L')

    # show the task that contain word 'paper':
    # tasks = Task.objects.filter(title__icontains= "p", status = 'PENDING')

    # shwo the task which status PENDING OR IN_PROGRESS:
    # tasks = Task.objects.filter(Q(status="PENDING") | Q(status="IN_PROGRESS"))

    # tasks = Task.objects.filter(status = "PENDING").exists()

    # select related query(OneToOne):
    # tasks = Task.objects.select_related('details')
    #same as reverse(OneToOne):
    # tasks = TaskDetail.objects.select_related('task')
    # 
    # select related query(Foreign key--> only one way):
    tasks = Task.objects.select_related('project').all()  #--> only task theke project k access kora jabe.
    # tasks = Project.objects.select_related('Task_set').all()  --> aita error asbe

    """prefetch related-->reverse foreign key and ManyToMany"""
    # For foreign key:
    # tasks = Project.objects.prefetch_related('task_set').all()

    # For ManyToMany:
    # tasks = Employee.objects.prefetch_related('tasks').all()

    """agregete"""
    # task_count= Task.objects.aggregate(num_task=Count('id'))
    """project er under a kotugula task ache """
    # annotate:
    projects = Project.objects.annotate(num_task=Count('task')).order_by('num_task')
    return render(request, "show_task.html", {"projects": projects})


