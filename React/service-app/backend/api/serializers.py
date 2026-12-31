import os
import re
from datetime import date

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from django.db.models import Avg
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Booking, Payment, ProviderProfile, Review, Service, UserProfile, Worker
from .permissions import get_user_profile

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


def _safe_role_and_status(user):
    profile = get_user_profile(user)
    if profile is not None:
        return profile.role, profile.status
    if user.is_superuser:
        return UserProfile.ROLE_ADMIN, (
            UserProfile.STATUS_ACTIVE if user.is_active else UserProfile.STATUS_INACTIVE
        )
    return UserProfile.ROLE_CUSTOMER, UserProfile.STATUS_INACTIVE


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    role, status = _safe_role_and_status(user)

    refresh['username'] = user.username
    refresh['email'] = user.email
    refresh['role'] = role
    refresh['status'] = status

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


def serialize_login_user(user):
    role, status = _safe_role_and_status(user)
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role': role,
        'status': status,
    }


def serialize_user_data(user):
    profile = get_user_profile(user)
    role, status = _safe_role_and_status(user)
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role': role,
        'contact': profile.contact if profile else None,
        'home_address': profile.home_address if profile else None,
        'area': profile.area if profile else None,
        'pincode': profile.pincode if profile else None,
        'status': status,
        'created_at': profile.created_at if profile else user.date_joined,
    }


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    home_address = serializers.CharField()
    contact = serializers.CharField(max_length=15)
    area = serializers.CharField(max_length=100)
    pincode = serializers.CharField(max_length=10)
    role = serializers.ChoiceField(
        choices=[
            (UserProfile.ROLE_CUSTOMER, 'Customer'),
            (UserProfile.ROLE_PROVIDER, 'Provider'),
        ],
        default=UserProfile.ROLE_CUSTOMER,
        required=False,
    )
    business_name = serializers.CharField(max_length=150, required=False, allow_blank=True)

    def validate_username(self, value):
        value = value.strip()
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('A user with this username already exists.')
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return value

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate_contact(self, value):
        value = value.strip()
        if not re.fullmatch(r'\+?\d{10,15}', value):
            raise serializers.ValidationError('Enter a valid contact number (10 to 15 digits).')
        return value

    def validate_pincode(self, value):
        value = value.strip()
        if not re.fullmatch(r'\d{6}', value):
            raise serializers.ValidationError('Enter a valid 6-digit pincode.')
        return value

    @transaction.atomic
    def create(self, validated_data):
        role = validated_data.get('role', UserProfile.ROLE_CUSTOMER)
        status = (
            UserProfile.STATUS_PENDING
            if role == UserProfile.ROLE_PROVIDER
            else UserProfile.STATUS_ACTIVE
        )

        # Suppress automatic signal creation so we create the profile once with full details.
        user = User(
            username=validated_data['username'],
            email=validated_data['email'],
            is_active=True,
        )
        user.set_password(validated_data['password'])
        user._skip_auto_profile = True
        user.save()

        UserProfile.objects.update_or_create(
            user=user,
            defaults={
                'role': role,
                'contact': validated_data['contact'],
                'home_address': validated_data['home_address'],
                'area': validated_data['area'],
                'pincode': validated_data['pincode'],
                'status': status,
            },
        )

        if role == UserProfile.ROLE_PROVIDER:
            ProviderProfile.objects.get_or_create(
                user=user,
                defaults={
                    'business_name': validated_data.get('business_name') or user.username,
                    'service_area': validated_data['area'],
                    'service_pincodes': validated_data['pincode'],
                    'is_verified': False,
                },
            )

        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs['email'].strip().lower()
        password = attrs['password']

        user = User.objects.select_related('profile').filter(email__iexact=email).first()
        if user is None or not user.check_password(password):
            raise serializers.ValidationError('Invalid email or password.')

        if not user.is_active:
            raise serializers.ValidationError('This account is inactive.')

        profile = get_user_profile(user)
        if profile is not None and profile.status == UserProfile.STATUS_INACTIVE:
            raise serializers.ValidationError('This account has been deactivated.')

        attrs['user'] = user
        return attrs


class ProfileUpdateSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(required=False)
    contact = serializers.CharField(max_length=15, required=False)
    home_address = serializers.CharField(required=False)
    area = serializers.CharField(max_length=100, required=False)
    pincode = serializers.CharField(max_length=10, required=False)

    def validate(self, attrs):
        user = self.instance
        profile = get_user_profile(user)
        if profile is None:
            raise serializers.ValidationError('User profile not found.')

        if 'role' in self.initial_data and self.initial_data.get('role') != profile.role:
            raise serializers.ValidationError({'role': 'You cannot change your own role.'})
        if 'status' in self.initial_data and self.initial_data.get('status') != profile.status:
            raise serializers.ValidationError({'status': 'You cannot change your own status.'})

        return attrs

    def validate_username(self, value):
        value = value.strip()
        if User.objects.filter(username__iexact=value).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError('A user with this username already exists.')
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return value

    def validate_contact(self, value):
        value = value.strip()
        if not re.fullmatch(r'\+?\d{10,15}', value):
            raise serializers.ValidationError('Enter a valid contact number (10 to 15 digits).')
        return value

    def validate_pincode(self, value):
        value = value.strip()
        if not re.fullmatch(r'\d{6}', value):
            raise serializers.ValidationError('Enter a valid 6-digit pincode.')
        return value

    @transaction.atomic
    def update(self, instance, validated_data):
        profile = get_user_profile(instance)

        user_fields = []
        for field in ('username', 'email'):
            if field in validated_data:
                setattr(instance, field, validated_data[field])
                user_fields.append(field)
        if user_fields:
            instance.save(update_fields=user_fields)

        profile_fields = []
        for field in ('contact', 'home_address', 'area', 'pincode'):
            if field in validated_data:
                setattr(profile, field, validated_data[field])
                profile_fields.append(field)
        if profile_fields:
            profile.save(update_fields=profile_fields + ['updated_at'])

        return instance


class AdminUserStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            (UserProfile.STATUS_ACTIVE, 'Active'),
            (UserProfile.STATUS_PENDING, 'Pending'),
            (UserProfile.STATUS_INACTIVE, 'Inactive'),
        ]
    )


class AdminProviderRejectSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, default='')


class ProviderProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    status = serializers.SerializerMethodField()

    class Meta:
        model = ProviderProfile
        fields = [
            'id',
            'user',
            'username',
            'email',
            'status',
            'business_name',
            'description',
            'service_area',
            'service_pincodes',
            'is_verified',
            'rejection_reason',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'user', 'username', 'email', 'status', 'is_verified', 'rejection_reason', 'created_at', 'updated_at']

    def get_status(self, obj):
        profile = get_user_profile(obj.user)
        return profile.status if profile else UserProfile.STATUS_INACTIVE


class ServiceSerializer(serializers.ModelSerializer):
    provider_username = serializers.CharField(source='provider.username', read_only=True)
    provider_business_name = serializers.SerializerMethodField()
    provider_area = serializers.SerializerMethodField()
    provider_rating = serializers.SerializerMethodField()
    provider_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = Service
        fields = [
            'id',
            'provider',
            'provider_id',
            'provider_username',
            'provider_business_name',
            'provider_area',
            'provider_rating',
            'name',
            'category',
            'description',
            'base_price',
            'estimated_duration',
            'service_area',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'provider', 'created_at', 'updated_at']

    def validate_base_price(self, value):
        if value <= 0:
            raise serializers.ValidationError('Base price must be greater than zero.')
        return value

    def get_provider_business_name(self, obj):
        pp = getattr(obj.provider, 'provider_profile', None)
        return pp.business_name if pp else obj.provider.username

    def get_provider_area(self, obj):
        profile = get_user_profile(obj.provider)
        return profile.area if profile else ''

    def get_provider_rating(self, obj):
        avg = Review.objects.filter(provider=obj.provider).aggregate(avg=Avg('rating'))['avg']
        return round(avg, 2) if avg is not None else None


class WorkerSerializer(serializers.ModelSerializer):
    provider_username = serializers.CharField(source='provider.username', read_only=True)

    class Meta:
        model = Worker
        fields = [
            'id',
            'provider',
            'provider_username',
            'name',
            'email',
            'phone',
            'skill',
            'experience',
            'availability',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'provider', 'created_at', 'updated_at']

    def validate_phone(self, value):
        value = value.strip()
        if not re.fullmatch(r'\+?\d{10,15}', value):
            raise serializers.ValidationError('Enter a valid phone number (10 to 15 digits).')
        return value


class BookingSerializer(serializers.ModelSerializer):
    customer_username = serializers.CharField(source='customer.username', read_only=True)
    provider_username = serializers.CharField(source='provider.username', read_only=True)
    service_name = serializers.CharField(source='service.name', read_only=True)
    worker_name = serializers.CharField(source='worker.name', read_only=True, default=None)

    class Meta:
        model = Booking
        fields = [
            'id',
            'customer',
            'customer_username',
            'provider',
            'provider_username',
            'service',
            'service_name',
            'worker',
            'worker_name',
            'address',
            'description',
            'preferred_date',
            'preferred_time',
            'confirmed_date',
            'confirmed_time',
            'amount',
            'image',
            'booking_status',
            'payment_status',
            'rejection_reason',
            'progress_notes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'customer',
            'provider',
            'worker',
            'confirmed_date',
            'confirmed_time',
            'amount',
            'booking_status',
            'payment_status',
            'rejection_reason',
            'progress_notes',
            'created_at',
            'updated_at',
        ]

    def validate_service(self, service):
        if not service.is_active:
            raise serializers.ValidationError('This service is currently unavailable.')
        provider_profile = get_user_profile(service.provider)
        if provider_profile is None or provider_profile.status != UserProfile.STATUS_ACTIVE:
            raise serializers.ValidationError('The provider for this service is currently unavailable.')
        return service

    def validate_preferred_date(self, value):
        if value and value < date.today():
            raise serializers.ValidationError('Preferred date cannot be in the past.')
        return value

    def validate_image(self, value):
        if value is None:
            return value
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            raise serializers.ValidationError('Unsupported image format. Allowed: jpg, jpeg, png, webp, gif.')
        if value.size > MAX_IMAGE_SIZE_BYTES:
            raise serializers.ValidationError('Image file size must not exceed 5 MB.')
        return value


class BookingRejectSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, default='')


class BookingAssignWorkerSerializer(serializers.Serializer):
    worker_id = serializers.IntegerField()
    confirmed_date = serializers.DateField(required=False, allow_null=True)
    confirmed_time = serializers.TimeField(required=False, allow_null=True)


class BookingProgressSerializer(serializers.Serializer):
    booking_status = serializers.ChoiceField(
        choices=[
            (Booking.STATUS_SCHEDULED, 'Scheduled'),
            (Booking.STATUS_IN_PROGRESS, 'In Progress'),
        ],
        required=False,
    )
    confirmed_date = serializers.DateField(required=False, allow_null=True)
    confirmed_time = serializers.TimeField(required=False, allow_null=True)
    progress_notes = serializers.CharField(required=False, allow_blank=True)


class BookingTransferSerializer(serializers.Serializer):
    provider_id = serializers.IntegerField()
    reason = serializers.CharField(required=False, allow_blank=True, default='')


class PaymentSerializer(serializers.ModelSerializer):
    customer_username = serializers.CharField(source='customer.username', read_only=True)
    service_name = serializers.CharField(source='booking.service.name', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id',
            'booking',
            'service_name',
            'customer',
            'customer_username',
            'amount',
            'gateway',
            'gateway_order_id',
            'transaction_id',
            'payment_status',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'customer',
            'amount',
            'gateway_order_id',
            'transaction_id',
            'payment_status',
            'created_at',
            'updated_at',
        ]


class AdminPaymentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['payment_status']


class ReviewSerializer(serializers.ModelSerializer):
    customer_username = serializers.CharField(source='customer.username', read_only=True)
    provider_username = serializers.CharField(source='provider.username', read_only=True)
    service_name = serializers.CharField(source='booking.service.name', read_only=True)

    class Meta:
        model = Review
        fields = [
            'id',
            'booking',
            'service_name',
            'customer',
            'customer_username',
            'provider',
            'provider_username',
            'rating',
            'comment',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'customer', 'provider', 'created_at', 'updated_at']

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError('Rating must be between 1 and 5.')
        return value
