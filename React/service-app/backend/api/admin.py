from django.contrib import admin

from .models import Booking, Payment, ProviderProfile, Review, Service, UserProfile, Worker


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'contact', 'area', 'pincode', 'status', 'created_at')
    list_filter = ('role', 'status', 'area')
    search_fields = ('user__username', 'user__email', 'contact', 'pincode')


@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'user', 'service_area', 'is_verified', 'created_at')
    list_filter = ('is_verified',)
    search_fields = ('business_name', 'user__username', 'service_area')


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'provider', 'base_price', 'service_area', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'category', 'provider__username')


@admin.register(Worker)
class WorkerAdmin(admin.ModelAdmin):
    list_display = ('name', 'provider', 'skill', 'phone', 'availability', 'is_active')
    list_filter = ('availability', 'is_active', 'skill')
    search_fields = ('name', 'phone', 'provider__username')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'service', 'customer', 'provider', 'worker', 'booking_status', 'payment_status', 'amount')
    list_filter = ('booking_status', 'payment_status')
    search_fields = ('customer__username', 'provider__username', 'service__name')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking', 'customer', 'amount', 'gateway', 'payment_status', 'created_at')
    list_filter = ('payment_status', 'gateway')
    search_fields = ('transaction_id', 'gateway_order_id', 'customer__username')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking', 'customer', 'provider', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('customer__username', 'provider__username', 'comment')
