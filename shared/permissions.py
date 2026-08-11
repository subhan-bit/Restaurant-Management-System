"""
Role-based access control built on Django's built-in Group system.

Roles used across the project:
  - 'Cashier' — POS access only
  - 'Manager' — POS + CRM + manager dashboard
  - Owner     — no group needed, use request.user.is_superuser (always passes)

Usage:
    from shared.permissions import role_required

    @role_required('Manager')
    def some_view(request):
        ...

    @role_required('Cashier', 'Manager')  # either role may access
    def some_shared_view(request):
        ...
"""
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def user_has_role(user, *group_names):
    """Superusers always pass. Otherwise user must be in at least one named group."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=group_names).exists()


def role_required(*group_names):
    """View decorator: requires login + membership in one of the given groups
    (or superuser, which always passes)."""
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped(request, *args, **kwargs):
            if not user_has_role(request.user, *group_names):
                raise PermissionDenied("You don't have permission to access this page.")
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator