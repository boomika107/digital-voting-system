
from django import forms
from .models import Election


class ElectionForm(forms.ModelForm):

    class Meta:
        model = Election

        fields = [
            'title',
            'description',
            'start_date',
            'end_date',
            'status',
        ]

        widgets = {
            'start_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
            'end_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
        }
from .models import Candidate

class CandidateForm(forms.ModelForm):
    class Meta:
        model = Candidate
        fields = [
            'name',
            'party_name',
            'position',
            'election',
            'description',
        ]