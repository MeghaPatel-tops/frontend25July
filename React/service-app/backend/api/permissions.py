from rest_framework.permissions import BasePermission

from .models import UserProfile


def get_user_profile(user):
    """Safely return the UserProfile for an authenticated user, or None."""
    if not user or not user.is_authenticated:
        return None
    try:
        return user.profile
    except (UserProfile.DoesNotExist, AttributeError):
        return None


def _get_role_and_status(user):
    """Return (profile, role, status) safely for a user."""
    if not user or not user.is_authenticated or not user.is_active:
        return None, None, None
    profile = get_user_profile(user)
    if profile is None:
        return None, None, None
    return profile, profile.role, profile.status


class IsActiveUser(BasePermission):
    """Allow access only to authenticated users with an active UserProfile."""

    message = 'Your account is inactive or missing a valid user profile.'

    def has_permission(self, request, view):
        profile, _, status = _get_role_and_status(request.user)
        if not request.user or not request.user.is_authenticated:
            self.message = 'Authentication credentials were not provided.'
            return False
        if not request.user.is_active:
            self.message = 'Your user account is inactive.'
            return False
        if profile is None:
            self.message = 'User profile not found.'
            return False
        if status == UserProfile.STATUS_PENDING:
            self.message = 'Your account is pending admin approval.'
            return False
        if status != UserProfile.STATUS_ACTIVE:
            self.message = 'Your account is inactive.'
            return False
        return True


class IsAdmin(BasePermission):
    """Allow access only to authenticated, active Admin users."""

    message = 'Admin access is required.'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            self.message = 'Authentication credentials were not provided.'
            return False
        if not request.user.is_active:
            self.message = 'Your user account is inactive.'
            return False
        profile = get_user_profile(request.user)
        if profile is None:
            self.message = 'User profile not found.'
            return False
        if profile.role != UserProfile.ROLE_ADMIN:
            self.message = 'Admin access is required.'
            return False
        if profile.status != UserProfile.STATUS_ACTIVE:
            self.message = 'Admin account is not active.'
            return False
        return True


class IsProvider(BasePermission):
    """Allow access only to authenticated, active (approved) Provider users."""

    message = 'Provider access is required.'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            self.message = 'Authentication credentials were not provided.'
            return False
        if not request.user.is_active:
            self.message = 'Your user account is inactive.'
            return False
        profile = get_user_profile(request.user)
        if profile is None:
            self.message = 'User profile not found.'
            return False
        if profile.role != UserProfile.ROLE_PROVIDER:
            self.message = 'Provider access is required.'
            return False
        if profile.status == UserProfile.STATUS_PENDING:
            self.message = 'Provider account is pending admin approval.'
            return False
        if profile.status != UserProfile.STATUS_ACTIVE:
            self.message = 'Provider account is inactive.'
            return False
        return True


class IsCustomer(BasePermission):
    """Allow access only to authenticated, active Customer users."""

    message = 'Customer access is required.'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            self.message = 'Authentication credentials were not provided.'
            return False
        if not request.user.is_active:
            self.message = 'Your user account is inactive.'
            return False
        profile = get_user_profile(request.user)
        if profile is None:
            self.message = 'User profile not found.'
            return False
        if profile.role != UserProfile.ROLE_CUSTOMER:
            self.message = 'Customer access is required.'
            return False
        if profile.status != UserProfile.STATUS_ACTIVE:
            self.message = 'Customer account is inactive.'
            return False
        return True


class IsAdminOrProviderOwner(BasePermission):
    """Object-level check: Admin or the owning Provider."""

    message = 'You do not have permission to access this provider resource.'

    def has_object_permission(self, request, view, obj):
        profile, role, status = _get_role_and_status(request.user)
        if profile is None or status != UserProfile.STATUS_ACTIVE:
            return False
        if role == UserProfile.ROLE_ADMIN:
            return True
        if role == UserProfile.ROLE_PROVIDER:
            owner_id = getattr(obj, 'provider_id', None)
            if owner_id is None:
                owner_id = getattr(obj, 'user_id', None)
            return owner_id == request.user.id
        return False


class IsAdminOrCustomerOwner(BasePermission):
    """Object-level check: Admin or the owning Customer."""

    message = 'You do not have permission to access this customer resource.'

    def has_object_permission(self, request, view, obj):
        profile, role, status = _get_role_and_status(request.user)
        if profile is None or status != UserProfile.STATUS_ACTIVE:
            return False
        if role == UserProfile.ROLE_ADMIN:
            return True
        if role == UserProfile.ROLE_CUSTOMER:
            return getattr(obj, 'customer_id', None) == request.user.id
        return False


class IsAdminOrParticipant(BasePermission):
    """Object-level check: Admin, owning Customer, or assigned Provider."""

    message = 'You do not have permission to access this record.'

    def has_object_permission(self, request, view, obj):
        profile, role, status = _get_role_and_status(request.user)
        if profile is None or status != UserProfile.STATUS_ACTIVE:
            return False
        if role == UserProfile.ROLE_ADMIN:
            return True
        if role == UserProfile.ROLE_CUSTOMER:
            return getattr(obj, 'customer_id', None) == request.user.id
        if role == UserProfile.ROLE_PROVIDER:
            return getattr(obj, 'provider_id', None) == request.user.id
        return False
