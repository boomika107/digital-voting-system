
from django.contrib import admin
from .models import Candidate, Vote, Election, AuditLog


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'party_name',
        'position',
        'election',
        'created_at',
        'has_profile_photo',
    )

    search_fields = (
        'name',
        'party_name',
    )

    list_filter = (
        'party_name',
        'position',
        'election',
    )

    readonly_fields = ('created_at',)

    def has_profile_photo(self, obj):
        return bool(obj.profile_photo)

    has_profile_photo.boolean = True
    has_profile_photo.short_description = 'Photo Uploaded'


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):

    list_display = (
        'voter',
        'candidate',
        'voted_at',
    )

    search_fields = (
        'voter__username',
        'candidate__name',
    )

    list_filter = (
        'candidate',
        'voted_at',
    )

    readonly_fields = (
        'voter',
        'candidate',
        'voted_at',
    )


@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'start_date',
        'end_date',
        'status',
    )

    list_filter = ('status',)

    search_fields = ('title',)

    list_editable = ('status',)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'action',
        'description',
        'timestamp',
        'ip_address',
    )

    search_fields = (
        'user__username',
        'action',
        'description',
        'ip_address',
    )

    list_filter = (
        'action',
        'timestamp',
    )

    readonly_fields = (
        'user',
        'action',
        'description',
        'timestamp',
        'ip_address',
    )
