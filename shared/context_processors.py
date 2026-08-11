def user_role(request):
    """
    Exposes {{ user_role }} to every template — used mainly by the navbar
    to show/hide links (POS, CUSTOMERS) without every view needing to pass it.
    Returns 'Manager', 'Cashier', or None. Superusers are handled separately
    via request.user.is_superuser in templates (they always see everything).
    """
    role = None
    user = getattr(request, 'user', None)

    if user and user.is_authenticated and not user.is_superuser:
        if user.groups.filter(name='Manager').exists():
            role = 'Manager'
        elif user.groups.filter(name='Cashier').exists():
            role = 'Cashier'

    return {'user_role': role}