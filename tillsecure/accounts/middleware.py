from django.shortcuts import redirect
from django.urls import resolve


class ForcePasswordChangeMiddleware:
    """
    Prevents users with must_change_password=True
    from accessing any page except password change & logout.
    """

    ALLOWED_URL_NAMES = {
        "force_password_change",
        "logout",
        "admin:logout",
    }

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user

        if user.is_authenticated and hasattr(user, "profile"):
            if user.profile.must_change_password:
                try:
                    current_url = resolve(request.path_info).url_name
                except Exception:
                    current_url = None

                if current_url not in self.ALLOWED_URL_NAMES:
                    return redirect("force_password_change")

        return self.get_response(request)
