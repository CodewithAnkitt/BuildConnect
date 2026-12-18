from functools import wraps
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse


def role_required(*allowed_roles):
    """Ensure the authenticated user has one of the allowed roles."""
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped_view(request, *args, **kwargs):
            if request.user.role not in allowed_roles:
                if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.content_type == "application/json":
                    return JsonResponse({"error": "Permission denied."}, status=403)
                return HttpResponseForbidden("You do not have permission to access this page.")
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
