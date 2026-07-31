from django.contrib.auth.decorators import user_passes_test


def owner_required(view_func):
    """Restricts a view to the business owner / staff dashboard users."""
    return user_passes_test(
        lambda u: u.is_authenticated and (u.is_owner or u.is_staff),
        login_url='accounts:login',
    )(view_func)
