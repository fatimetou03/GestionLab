# ==================== DECORATEURS PERSONNALISÉS ====================

from django.contrib import messages
from django.shortcuts import redirect


def admin_required(view_func):
    """Décorateur pour restreindre l'accès aux administrateurs"""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_superuser and request.user.role != 'ADMIN':
            messages.error(request, "Accès non autorisé.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper

def role_required(allowed_roles):
    """Décorateur pour restreindre par rôle"""
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if (request.user.role not in allowed_roles and 
                not request.user.is_superuser):
                messages.error(request, "Accès non autorisé.")
                return redirect('dashboard')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
