from django.contrib import admin
from .models import (
    Profile,
    Submission,
    Review,
    AuditLog,
    MentorAssignmentHistory
)

admin.site.register(Profile)
admin.site.register(Submission)
admin.site.register(Review)
admin.site.register(AuditLog)
admin.site.register(MentorAssignmentHistory)