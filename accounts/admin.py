
from django.contrib import admin
from django.contrib import messages
from .models import VoterProfile


@admin.register(VoterProfile)
class VoterProfileAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "voter_id",
        "is_eligible",
        "created_at",
    )

    list_filter = (
        "is_eligible",
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "voter_id",
    )

    ordering = ("-created_at",)

    actions = [
        "approve_voters",
        "reject_voters",
    ]

    @admin.action(description="Approve selected voters")
    def approve_voters(self, request, queryset):

        updated = queryset.update(is_eligible=True)

        self.message_user(
            request,
            f"{updated} voter(s) approved successfully.",
            messages.SUCCESS
        )

    @admin.action(description="Reject selected voters")
    def reject_voters(self, request, queryset):

        updated = queryset.update(is_eligible=False)

        self.message_user(
            request,
            f"{updated} voter(s) rejected successfully.",
            messages.WARNING
        )
