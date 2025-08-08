from django.db import models
from django.db.models.signals import post_save, pre_save, m2m_changed, post_delete
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings

# Create your models here.

class Task(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In progress'),
        ('COMPLETED', 'Completed')

    ]
    project = models.ForeignKey(
        "Project", on_delete=models.CASCADE, default=1
    )
    assigned_to = models.ManyToManyField(settings.AUTH_USER_MODEL,
                related_name="tasks"
                )
    title = models.CharField(max_length=250)
    description = models.TextField()
    due_date = models.DateField()
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default="PENDING"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.title



    # reverse relation --> TaskDetails_set (only foreign key er jonno
                # --> OneToOne relation er khetre just name diye access kora jay
                # EX: taskdetail)
    #--> 2 ta model er modhe jokhon kono relation make kora hoy
    #--> tokhon django automatic akta Reverse Relation make kore.,

# One to One
#--> 
# Many to One
#--> suppose onekgula task er madhome akta project hoy. ai dhoroner relation k bola hoy many to one relation.
# Many to Many
#--> akjon employee onekgula kaj er jonno assign thakte pare abar 
    # akta task er jonno onekgula employee assign thakte pare

class TaskDetail(models.Model):
    HIGH = 'H'
    MEDIUM = 'M'
    LOW = 'L'
    PRIORITY_OPTIONS = (
        (HIGH, 'High'),
        (MEDIUM, 'Medium'),
        (LOW, 'Low')
    )

    task = models.OneToOneField(Task, 
                on_delete=models.CASCADE,
                related_name="details" ,     #changed related name
            )
    asset = models.ImageField(upload_to='tasks_asset', blank=True, null=True, default='tasks_asset/default.jpg')
    priority = models.CharField(
        max_length=1, choices=PRIORITY_OPTIONS, default=LOW)

    notes = models.CharField(max_length=200, blank=True, null=True)     # Optional field

    def __str__(self):
        return f"Details form Task: {self.task.title}"

# ORM--> Object Relational Mapper
# Task.objects.get(id=2) --> django te airokom
# select * from task where id =2 --> sql a airokom
# ai process kei ORM bole.

class Project(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField()
    def __str__(self):
        return self.name
    
# signal:
#--> post_save:
# @receiver(post_save, sender=Task)
# def notify_task_creation(sender, instance,created, **kwargs):
#     if created:
#         print('sender', sender)
#         print('instance', instance)
#         print(kwargs)
#         instance.is_completed = True
#         instance.save()

# --> pre_save:
# @receiver(pre_save, sender=Task)
# def notify_employees_on_task_creation(sender, instance, **kwargs):
#     print('sender', sender)
#     print('instance', instance)
#     print(kwargs)

#     instance.is_completed = True




