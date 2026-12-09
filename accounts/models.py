
from django.db import models
from django.contrib.auth.models import User

class VoterProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    voter_id = models.CharField(
        max_length=30,
        unique=True
    )

    is_eligible = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.user.username