from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Job, Application


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_hr', 'is_candidate', 'is_verified_hr', 'is_staff')
    list_filter = ('is_hr', 'is_candidate', 'is_verified_hr')
    fieldsets = UserAdmin.fieldsets + (
        ('Role Info', {'fields': ('is_hr', 'is_candidate', 'is_verified_hr')}),
    )

    # Action to verify HR users quickly
    actions = ['verify_hr_users']

    @admin.action(description='Verify selected HR users')
    def verify_hr_users(self, request, queryset):
        queryset.update(is_verified_hr=True)


class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'posted_by', 'created_at', 'is_active')
    list_filter = ('job_type', 'is_active')


class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'job', 'status', 'applied_at')
    list_filter = ('status',)


admin.site.register(User, CustomUserAdmin)
admin.site.register(Job, JobAdmin)
admin.site.register(Application, ApplicationAdmin)