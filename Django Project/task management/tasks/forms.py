from django import forms
from tasks.models import Task,TaskDetail

#--> Django Form:
class TaskForm(forms.Form):
    title = forms.CharField(max_length=250, label="Task Title")
    description = forms.CharField(max_length=250, widget=forms.Textarea, label="Text Description")

    due_date = forms.DateField(widget=forms.SelectDateWidget, label="Due Date")
    assigned_to = forms.MultipleChoiceField(widget=forms.CheckboxSelectMultiple, choices=[], label="Assigned TO")

    def __init__(self, *args, **kwargs):
        # print(args, kwargs)           
        employees = kwargs.pop("employees",[])      

        super().__init__(*args, **kwargs)       # args and kwargs unpack kore pathalam
        self.fields['assigned_to'].choices=[(emp.id, emp.name) for emp in employees]
        
class StyledFormMixin:
    """Mixing to apply style to form field"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styled_widgets()
    
    default_classes= "border border-black-300 w-full m-1 rounded-sm shadow-sm focus:border-rose-500 focus:ring-rose-500 px-3 py-2"
    def apply_styled_widgets(self):
        for field_name, field in self.fields.items():
            if isinstance(field.widget, (forms.TextInput, forms.Textarea)):
                field.widget.attrs.update({
                    'class': self.default_classes,
                    'placeholder': f"Enter {field.label.lower()}"
                })
            elif isinstance(field.widget, forms.Textarea):
                field.widget.attrs.update({
                    'class': self.default_classes,
                    'placeholder': f"Enter {field.label.lower()}"
                })
            elif isinstance(field.widget, forms.SelectDateWidget):
                field.widget.attrs.update({
                    'class': self.default_classes
                })
            elif isinstance(field.widget, forms.CheckboxSelectMultiple):
                field.widget.attrs.update({
                    'class': "space-y-2"
                })  
                


#--> Django Model Form:
class TaskModelForm(StyledFormMixin,forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'due_date','assigned_to']   #--> j field gula show korbe
        #jsokol class a condition reach korbe na. oigular attr k chinay dite hobe aivabe:
        widgets = {
            'due_date': forms.SelectDateWidget,
            'assigned_to': forms.CheckboxSelectMultiple
        }
        # exclude = ['is_completed', 'created_at', 'update_at'] --> jsokol field gula bad jabe
        """Manual widget"""
        # widgets = {
        #     'title':forms.TextInput(attrs={
        #         'class': "border-2 border-gray-300 w-full rounded-lg "
        #         "shadow-sm focus:border-rose-500 focus:ring-rose-500 py-2",
        #         'placeholder':" Enter a descriptive task title"            
        #     }),
        #     'description':forms.Textarea(attrs={
        #         'class': "border-2 border-gray-300 w-full rounded-lg "
        #         "shadow-sm focus:border-rose-500 focus:ring-rose-500",
        #         'placeholder':" Provide detail task information" 
        #         'rown': 5,           
        #     }),

        #     'due_date': forms.SelectDateWidget(attrs={
        #         'class': "border-2 border-gray-700 bg-gray-500 rounded-lg "
        #         "shadow-sm focus:border-rose-500 focus:ring-rose-500",
        #     }),
        #     'assign_to': forms.CheckboxSelectMultiple(attrs={
        #         'class': "space-y-2",            
        #     })

        # }
        

    
class TaskDetailModelForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model= TaskDetail
        fields = ['priority', 'notes', 'asset']
    
