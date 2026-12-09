
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from .models import VoterProfile


class VoterRegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    voter_id = forms.CharField(
        max_length=30,
        required=True,
        label="Voter ID"
    )

    class Meta:
        model = User
        fields = ("username", "email")

    def clean_voter_id(self):
        voter_id = self.cleaned_data["voter_id"].strip()

        if VoterProfile.objects.filter(voter_id=voter_id).exists():
            raise forms.ValidationError(
                "This Voter ID is already registered."
            )

        return voter_id

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]

        if commit:
            user.save()

            VoterProfile.objects.create(
                user=user,
                voter_id=self.cleaned_data["voter_id"],
                is_eligible=False
            )

        return user
