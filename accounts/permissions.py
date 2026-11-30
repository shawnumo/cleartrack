# SPDX-License-Identifier: MIT
"""Role checks shared by all views (user-level security, Week 5-6).

Views call `role_required(...)` so that each user reaches only the functions
meant for their role. Object-level checks (e.g. "is this *my* transcript?")
live in each app's service layer.
"""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import User


def role_required(*roles: str):
    """Allow the view only for logged-in users whose role is in `roles`.

    System administrators are always allowed.
    """

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            user: User = request.user
            if user.is_system_admin or user.role in roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied("Your role cannot open this page.")

        return wrapper

    return decorator
