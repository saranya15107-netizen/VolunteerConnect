from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect
def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            role = getattr(getattr(request.user, "profile", None), "role", "")
            if not request.user.is_authenticated or (role not in roles and not request.user.is_superuser):
                messages.error(request, "You do not have permission to perform that action.")
                return redirect("dashboard")
            return view(request, *args, **kwargs)
        return wrapped
    return decorator
