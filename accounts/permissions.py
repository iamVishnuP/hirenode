from rest_framework.permissions import BasePermission

class IsEmployer(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == 'employer'
        )

    def has_object_permission(self, request, view, obj):

        if hasattr(obj, 'user'):
            return obj.user == request.user

        if hasattr(obj, 'employer'):
            return obj.employer.user == request.user

        if hasattr(obj, 'job'):
            return obj.job.employer.user == request.user

        if hasattr(obj, 'job_application'):
            return obj.job_application.job.employer.user == request.user

        return False

class IsJobSeeker(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == 'job_seeker'
        )

    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'user'):
            return obj.user == request.user

        if hasattr(obj, 'job_seeker'):
            return obj.job_seeker.user == request.user

        if hasattr(obj, 'status'):
            return obj.status == 'published'

        return False