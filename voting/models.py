
from django.db import models
from django.core.exceptions import ValidationError


class Candidate(models.Model):

    name = models.CharField(max_length=100)

    party_name = models.CharField(max_length=100)

    position = models.CharField(max_length=100)
    election = models.ForeignKey(
    'Election',
    on_delete=models.CASCADE,
    related_name='candidates',
    null=True,
    blank=True
)

    description = models.TextField(blank=True)
    profile_photo = models.ImageField(
    upload_to='candidate_photos/',
    blank=True,
    null=True
)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

from django.conf import settings



class Vote(models.Model):

    voter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='votes'
    )

    election = models.ForeignKey(
        'Election',
        on_delete=models.PROTECT,
        related_name='votes',
        null=True,
        blank=True
    )

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.PROTECT
    )

    voted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['voter', 'election'],
                name='unique_vote_per_voter_per_election'
            )
        ]

    def __str__(self):
       return f"{self.voter.username}-{self.candidate.name}"
class Election(models.Model):

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('ACTIVE', 'Active'),
        ('CLOSED', 'Closed'),
    ]

    title = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    start_date = models.DateTimeField()

    end_date = models.DateTimeField()

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='DRAFT'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def clean(self):
        if self.start_date and self.end_date:
            if self.end_date <= self.start_date:
                raise ValidationError({
                    'end_date': 'End date must be later than start date.'
                })

class AuditLog(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs'
    )

    action = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    timestamp = models.DateTimeField(auto_now_add=True)

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.action} - {self.timestamp}"