from django.db.models.signals import post_save, pre_save, m2m_changed, post_delete
from django.dispatch import receiver
from django.core.mail import send_mail
from tasks.models import Task, TaskDetail
from django.core.exceptions import ObjectDoesNotExist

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

@receiver(m2m_changed, sender=Task.assigned_to.through)
def notify_employees_on_task_creation(sender, instance, action, **kwargs):
    if action:
        print(instance, instance.assigned_to.all())
        assigned_emails = [emp.email for emp in instance.assigned_to.all()]
        print('checking...', assigned_emails)

        send_mail(
            "New Task Assigned",
            f"You have been assigned to the task: {instance.title} ",
            "smyrbn.10oct.2001@gmail.com",
            assigned_emails,
            fail_silently=False
        )

@receiver(post_delete, sender=Task)
def delete_associate_details(sender, instance, **kwargs):
    try:
        # Safe fetch — doesn't raise error if not found
        detail = TaskDetail.objects.filter(task=instance).first()
        if detail:
            detail.delete()
            print(f"[Signal] Deleted TaskDetail for '{instance.title}'")
        else:
            print(f"[Signal] No TaskDetail for '{instance.title}' — nothing to delete.")
    except Exception as e:
        print(f"[Signal E]")