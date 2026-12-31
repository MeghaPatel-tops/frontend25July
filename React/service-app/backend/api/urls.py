from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    AdminApproveProviderView,
    AdminBookingListView,
    AdminBookingTransferView,
    AdminCustomerListView,
    AdminDashboardView,
    AdminPaymentDetailView,
    AdminPaymentListView,
    AdminPendingProviderListView,
    AdminProviderListView,
    AdminRejectProviderView,
    AdminReviewDetailView,
    AdminReviewListView,
    AdminUserStatusView,
    BookingAcceptView,
    BookingAssignWorkerView,
    BookingCompleteView,
    BookingDetailView,
    BookingListCreateView,
    BookingProgressView,
    BookingRejectView,
    CustomerDashboardView,
    LoginView,
    PaymentDetailView,
    PaymentListCreateView,
    ProfileView,
    ProviderBusinessProfileView,
    ProviderDashboardView,
    ProviderEarningsView,
    RegisterView,
    ReviewDetailView,
    ReviewListCreateView,
    ServiceDetailView,
    ServiceListCreateView,
    WorkerDetailView,
    WorkerListCreateView,
)

urlpatterns = [
    # Authentication & Profile
    path('auth/register/', RegisterView.as_view(), name='auth-register'),
    path('auth/login/', LoginView.as_view(), name='auth-login'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='auth-token-refresh'),
    path('auth/profile/', ProfileView.as_view(), name='auth-profile'),

    # Admin RBAC endpoints
    path('admin/dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('admin/customers/', AdminCustomerListView.as_view(), name='admin-customers'),
    path('admin/providers/', AdminProviderListView.as_view(), name='admin-providers'),
    path('admin/providers/pending/', AdminPendingProviderListView.as_view(), name='admin-providers-pending'),
    path('admin/providers/<int:user_id>/approve/', AdminApproveProviderView.as_view(), name='admin-provider-approve'),
    path('admin/providers/<int:user_id>/reject/', AdminRejectProviderView.as_view(), name='admin-provider-reject'),
    path('admin/users/<int:user_id>/status/', AdminUserStatusView.as_view(), name='admin-user-status'),
    path('admin/bookings/', AdminBookingListView.as_view(), name='admin-bookings'),
    path('admin/bookings/<int:pk>/transfer/', AdminBookingTransferView.as_view(), name='admin-booking-transfer'),
    path('admin/payments/', AdminPaymentListView.as_view(), name='admin-payments'),
    path('admin/payments/<int:pk>/', AdminPaymentDetailView.as_view(), name='admin-payment-detail'),
    path('admin/reviews/', AdminReviewListView.as_view(), name='admin-reviews'),
    path('admin/reviews/<int:pk>/', AdminReviewDetailView.as_view(), name='admin-review-detail'),

    # Provider RBAC endpoints
    path('provider/dashboard/', ProviderDashboardView.as_view(), name='provider-dashboard'),
    path('provider/business-profile/', ProviderBusinessProfileView.as_view(), name='provider-business-profile'),
    path('provider/earnings/', ProviderEarningsView.as_view(), name='provider-earnings'),

    # Customer RBAC endpoints
    path('customer/dashboard/', CustomerDashboardView.as_view(), name='customer-dashboard'),

    # Services
    path('services/', ServiceListCreateView.as_view(), name='service-list-create'),
    path('services/<int:pk>/', ServiceDetailView.as_view(), name='service-detail'),

    # Workers
    path('workers/', WorkerListCreateView.as_view(), name='worker-list-create'),
    path('workers/<int:pk>/', WorkerDetailView.as_view(), name='worker-detail'),

    # Bookings
    path('bookings/', BookingListCreateView.as_view(), name='booking-list-create'),
    path('bookings/<int:pk>/', BookingDetailView.as_view(), name='booking-detail'),
    path('bookings/<int:pk>/accept/', BookingAcceptView.as_view(), name='booking-accept'),
    path('bookings/<int:pk>/reject/', BookingRejectView.as_view(), name='booking-reject'),
    path('bookings/<int:pk>/assign-worker/', BookingAssignWorkerView.as_view(), name='booking-assign-worker'),
    path('bookings/<int:pk>/progress/', BookingProgressView.as_view(), name='booking-progress'),
    path('bookings/<int:pk>/complete/', BookingCompleteView.as_view(), name='booking-complete'),

    # Payments
    path('payments/', PaymentListCreateView.as_view(), name='payment-list-create'),
    path('payments/<int:pk>/', PaymentDetailView.as_view(), name='payment-detail'),

    # Reviews
    path('reviews/', ReviewListCreateView.as_view(), name='review-list-create'),
    path('reviews/<int:pk>/', ReviewDetailView.as_view(), name='review-detail'),
]
