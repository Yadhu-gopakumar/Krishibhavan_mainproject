from django import forms
from .models import Notification
from .models import Scheme
from .models import WorkDiaryEntry

class SchemeForm(forms.ModelForm):
    # Define as MultipleChoice to match Admin logic
    castes = forms.MultipleChoiceField(
        choices=Scheme.CASTE_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=True,
        help_text="If 'All Castes' is selected, others will be ignored."
    )

    class Meta:
        model = Scheme
        fields = ['title', 'description', 'castes', 'document']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'search-input', 'placeholder': 'Enter scheme title'}),
            'description': forms.Textarea(attrs={'class': 'search-input', 'placeholder': 'Describe the scheme...', 'rows': 4}),
            'document': forms.FileInput(attrs={'class': 'search-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Convert stored string "general,sc" back to list ['general', 'sc'] for checkboxes
        if self.instance and self.instance.pk and self.instance.castes:
            self.initial['castes'] = self.instance.castes.split(',')

    def clean_castes(self):
        castes = self.cleaned_data.get("castes", [])
        if "all" in castes and len(castes) > 1:
            raise forms.ValidationError("If 'All Castes' is selected, do not select other castes.")
        # Store as string for the model
        return ",".join(castes)



class NotificationForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = ['title', 'description', 'pdf']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'search-input', 'placeholder': 'Enter notification title'}),
            'description': forms.Textarea(attrs={'class': 'search-input', 'placeholder': 'Enter detailed description...', 'rows': 5}),
            'pdf': forms.FileInput(attrs={'class': 'search-input'}),
        }



class WorkDiaryForm(forms.ModelForm):
    class Meta:
        model = WorkDiaryEntry
        fields = ["date", "time_from", "time_to", "place_from", "place_to", "distance_km", "mode_of_conveyance", "work_done", "day_type"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "time_from": forms.TimeInput(attrs={"type": "time"}),
            "time_to": forms.TimeInput(attrs={"type": "time"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        day_type = cleaned_data.get("day_type")
        
        # If it's a working day, ensure time and work_done are provided
        if day_type == "WORKING":
            if not cleaned_data.get("time_from"):
                self.add_error('time_from', "Time is required for working days.")
            if not cleaned_data.get("work_done"):
                self.add_error('work_done', "Please describe the work done.")
        
        return cleaned_data