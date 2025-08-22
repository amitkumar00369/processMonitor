 
from rest_framework.permissions import BasePermission
from django.conf import settings


class HasAPIKey(BasePermission):
    message = "Invalid or missing API key. Send X-API-KEY header."


    def has_permission(self, request, view):
        key = request.headers.get("X-API-KEY")
        return bool(key and key == getattr(settings, "API_KEY", None))