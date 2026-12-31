import uuid

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Booking, Payment, ProviderProfile, Review, Service, UserProfile, Worker
from .permissions import (
    IsActiveUser,
    IsAdmin,
    IsAdminOrParticipant,
    IsAdminOrProviderOwner,
    IsCustomer,
    IsProvider,
    get_user_profile,
)
from .serializers import (
    AdminPaymentUpdateSerializer,
    AdminProviderRejectSerializer,
    AdminUserStatusSerializer,
    BookingAssignWorkerSerializer,
    BookingProgressSerializer,
    BookingRejectSerializer,
    BookingSerializer,
    BookingTransferSerializer,
    LoginSerializer,
    PaymentSerializer,
    ProfileUpdateSerializer,
    ProviderProfileSerializer,
    RegisterSerializer,
    ReviewSerializer,
    ServiceSerializer,
    WorkerSerializer,
    get_tokens_for_user,
    serialize_login_user,
    serialize_user_data,
)


# ---------------------------------------------------------------------------
# Auth & Profile Views
# ---------------------------------------------------------------------------

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tokens = get_tokens_for_user(user)
        return Response(
            {
                'message': 'User registered successfully.',
                'user': serialize_user_data(user),
                'tokens': tokens,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        tokens = get_tokens_for_user(user)
        return Response(
            {
                'access': tokens['access'],
                'refresh': tokens['refresh'],
                'user': serialize_login_user(user),
            },
            status=status.HTTP_200_OK,
        )


class ProfileView(APIView):
    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH'):
            return [IsAuthenticated(), IsActiveUser()]
        return [IsAuthenticated()]

    def get(self, request):
        return Response(
            {
                'message': 'Protected route accessed successfully.',
                'user': serialize_user_data(request.user),
            },
            status=status.HTTP_200_OK,
        )

    def _update_profile(self, request, partial=False):
        serializer = ProfileUpdateSerializer(
            instance=request.user,
            data=request.data,
            partial=partial,
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                'message': 'Profile updated successfully.',
                'user': serialize_user_data(user),
            },
            status=status.HTTP_200_OK,
        )

    def put(self, request):
        return self._update_profile(request, partial=False)

    def patch(self, request):
        return self._update_profile(request, partial=True)


# ---------------------------------------------------------------------------
# Admin Views
# ---------------------------------------------------------------------------

class AdminDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        total_revenue = (
            Payment.objects.filter(payment_status=Payment.STATUS_PAID)
            .aggregate(total=Sum('amount'))['total']
            or 0
        )
        return Response(
            {
                'stats': {
                    'total_customers': UserProfile.objects.filter(role=UserProfile.ROLE_CUSTOMER).count(),
                    'total_providers': UserProfile.objects.filter(role=UserProfile.ROLE_PROVIDER).count(),
                    'pending_providers': UserProfile.objects.filter(
                        role=UserProfile.ROLE_PROVIDER,
                        status=UserProfile.STATUS_PENDING,
                    ).count(),
                    'active_providers': UserProfile.objects.filter(
                        role=UserProfile.ROLE_PROVIDER,
                        status=UserProfile.STATUS_ACTIVE,
                    ).count(),
                    'inactive_providers': UserProfile.objects.filter(
                        role=UserProfile.ROLE_PROVIDER,
                        status=UserProfile.STATUS_INACTIVE,
                    ).count(),
                    'total_workers': Worker.objects.count(),
                    'total_services': Service.objects.count(),
                    'total_bookings': Booking.objects.count(),
                    'pending_bookings': Booking.objects.filter(booking_status=Booking.STATUS_PENDING).count(),
                    'completed_bookings': Booking.objects.filter(booking_status=Booking.STATUS_COMPLETED).count(),
                    'total_revenue': total_revenue,
                    'total_reviews': Review.objects.count(),
                }
            },
            status=status.HTTP_200_OK,
        )


class AdminCustomerListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        qs = User.objects.select_related('profile').filter(profile__role=UserProfile.ROLE_CUSTOMER)
        status_filter = request.query_params.get('status')
        search = request.query_params.get('search')
        if status_filter:
            qs = qs.filter(profile__status=status_filter)
        if search:
            qs = qs.filter(Q(username__icontains=search) | Q(email__icontains=search))
        data = [serialize_user_data(u) for u in qs.order_by('-date_joined')]
        return Response(data, status=status.HTTP_200_OK)


class AdminProviderListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        qs = User.objects.select_related('profile', 'provider_profile').filter(
            profile__role=UserProfile.ROLE_PROVIDER
        )
        status_filter = request.query_params.get('status')
        search = request.query_params.get('search')
        if status_filter:
            qs = qs.filter(profile__status=status_filter)
        if search:
            qs = qs.filter(
                Q(username__icontains=search)
                | Q(email__icontains=search)
                | Q(provider_profile__business_name__icontains=search)
            )
        results = []
        for user in qs.order_by('-date_joined'):
            item = serialize_user_data(user)
            pp = getattr(user, 'provider_profile', None)
            item['business_name'] = pp.business_name if pp else user.username
            item['service_area'] = pp.service_area if pp else item['area']
            item['is_verified'] = pp.is_verified if pp else False
            item['rejection_reason'] = pp.rejection_reason if pp else ''
            results.append(item)
        return Response(results, status=status.HTTP_200_OK)


class AdminPendingProviderListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        qs = User.objects.select_related('profile', 'provider_profile').filter(
            profile__role=UserProfile.ROLE_PROVIDER,
            profile__status=UserProfile.STATUS_PENDING,
        ).order_by('-date_joined')
        results = []
        for user in qs:
            item = serialize_user_data(user)
            pp = getattr(user, 'provider_profile', None)
            item['business_name'] = pp.business_name if pp else user.username
            item['service_area'] = pp.service_area if pp else item['area']
            item['is_verified'] = pp.is_verified if pp else False
            results.append(item)
        return Response(results, status=status.HTTP_200_OK)


class AdminApproveProviderView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @transaction.atomic
    def patch(self, request, user_id):
        provider = get_object_or_404(
            User.objects.select_related('profile'),
            id=user_id,
            profile__role=UserProfile.ROLE_PROVIDER,
        )
        profile = provider.profile
        profile.status = UserProfile.STATUS_ACTIVE
        profile.save(update_fields=['status', 'updated_at'])

        if not provider.is_active:
            provider.is_active = True
            provider.save(update_fields=['is_active'])

        provider_profile, _ = ProviderProfile.objects.get_or_create(
            user=provider,
            defaults={
                'business_name': provider.username,
                'service_area': profile.area,
                'service_pincodes': profile.pincode,
            },
        )
        provider_profile.is_verified = True
        provider_profile.rejection_reason = ''
        provider_profile.save(update_fields=['is_verified', 'rejection_reason', 'updated_at'])

        return Response(
            {
                'message': 'Provider approved successfully.',
                'user': serialize_user_data(provider),
            },
            status=status.HTTP_200_OK,
        )


class AdminRejectProviderView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @transaction.atomic
    def patch(self, request, user_id):
        provider = get_object_or_404(
            User.objects.select_related('profile'),
            id=user_id,
            profile__role=UserProfile.ROLE_PROVIDER,
        )
        serializer = AdminProviderRejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        profile = provider.profile
        profile.status = UserProfile.STATUS_INACTIVE
        profile.save(update_fields=['status', 'updated_at'])

        provider_profile, _ = ProviderProfile.objects.get_or_create(
            user=provider,
            defaults={
                'business_name': provider.username,
                'service_area': profile.area,
                'service_pincodes': profile.pincode,
            },
        )
        provider_profile.is_verified = False
        provider_profile.rejection_reason = serializer.validated_data.get('reason', '')
        provider_profile.save(update_fields=['is_verified', 'rejection_reason', 'updated_at'])

        return Response(
            {
                'message': 'Provider rejected/deactivated.',
                'user': serialize_user_data(provider),
            },
            status=status.HTTP_200_OK,
        )


class AdminUserStatusView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @transaction.atomic
    def patch(self, request, user_id):
        target_user = get_object_or_404(User.objects.select_related('profile'), id=user_id)
        serializer = AdminUserStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data['status']

        if target_user.id == request.user.id and new_status != UserProfile.STATUS_ACTIVE:
            return Response(
                {'detail': 'You cannot deactivate your own admin account.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        profile = get_user_profile(target_user)
        if profile is None:
            return Response(
                {'detail': 'User profile not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        profile.status = new_status
        profile.save(update_fields=['status', 'updated_at'])

        target_user.is_active = new_status != UserProfile.STATUS_INACTIVE
        target_user.save(update_fields=['is_active'])

        if profile.role == UserProfile.ROLE_PROVIDER:
            ProviderProfile.objects.filter(user=target_user).update(
                is_verified=(new_status == UserProfile.STATUS_ACTIVE)
            )

        return Response(
            {
                'message': f'User status updated to {new_status}.',
                'user': serialize_user_data(target_user),
            },
            status=status.HTTP_200_OK,
        )


class AdminBookingListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        qs = Booking.objects.select_related('customer', 'provider', 'service', 'worker').all()
        status_filter = request.query_params.get('status')
        if status_filter:
            qs = qs.filter(booking_status=status_filter)
        serializer = BookingSerializer(qs.order_by('-created_at'), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AdminBookingTransferView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @transaction.atomic
    def patch(self, request, pk):
        booking = get_object_or_404(Booking.objects.select_related('worker'), pk=pk)
        serializer = BookingTransferSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_provider = get_object_or_404(
            User.objects.select_related('profile'),
            id=serializer.validated_data['provider_id'],
            profile__role=UserProfile.ROLE_PROVIDER,
            profile__status=UserProfile.STATUS_ACTIVE,
        )

        if booking.worker and booking.worker.provider_id != new_provider.id:
            old_worker = booking.worker
            old_worker.availability = Worker.AVAILABILITY_AVAILABLE
            old_worker.save(update_fields=['availability', 'updated_at'])
            booking.worker = None

        booking.provider = new_provider
        booking.booking_status = Booking.STATUS_TRANSFERRED
        reason = serializer.validated_data.get('reason', '')
        if reason:
            booking.progress_notes = f"Transferred: {reason}"
        booking.save()

        return Response(BookingSerializer(booking).data, status=status.HTTP_200_OK)


class AdminPaymentListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        qs = Payment.objects.select_related('booking', 'booking__service', 'customer').order_by('-created_at')
        return Response(PaymentSerializer(qs, many=True).data, status=status.HTTP_200_OK)


class AdminPaymentDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @transaction.atomic
    def patch(self, request, pk):
        payment = get_object_or_404(Payment.objects.select_related('booking'), pk=pk)
        serializer = AdminPaymentUpdateSerializer(payment, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        payment = serializer.save()

        payment.booking.payment_status = payment.payment_status
        payment.booking.save(update_fields=['payment_status', 'updated_at'])
        return Response(PaymentSerializer(payment).data, status=status.HTTP_200_OK)


class AdminReviewListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        qs = Review.objects.select_related('booking', 'booking__service', 'customer', 'provider').order_by('-created_at')
        return Response(ReviewSerializer(qs, many=True).data, status=status.HTTP_200_OK)


class AdminReviewDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def delete(self, request, pk):
        review = get_object_or_404(Review, pk=pk)
        review.delete()
        return Response({'message': 'Review deleted successfully.'}, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# Provider Views
# ---------------------------------------------------------------------------

class ProviderDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsProvider]

    def get(self, request):
        bookings = Booking.objects.filter(provider=request.user)
        total_earnings = (
            Payment.objects.filter(
                booking__provider=request.user,
                payment_status=Payment.STATUS_PAID,
            ).aggregate(total=Sum('amount'))['total']
            or 0
        )
        workers = Worker.objects.filter(provider=request.user, is_active=True)

        return Response(
            {
                'stats': {
                    'total_requests': bookings.count(),
                    'pending_requests': bookings.filter(
                        booking_status__in=[Booking.STATUS_PENDING, Booking.STATUS_TRANSFERRED]
                    ).count(),
                    'active_jobs': bookings.filter(
                        booking_status__in=[
                            Booking.STATUS_ACCEPTED,
                            Booking.STATUS_ASSIGNED,
                            Booking.STATUS_SCHEDULED,
                            Booking.STATUS_IN_PROGRESS,
                        ]
                    ).count(),
                    'completed_jobs': bookings.filter(booking_status=Booking.STATUS_COMPLETED).count(),
                    'total_workers': workers.count(),
                    'available_workers': workers.filter(availability=Worker.AVAILABILITY_AVAILABLE).count(),
                    'total_services': Service.objects.filter(provider=request.user).count(),
                    'total_earnings': total_earnings,
                }
            },
            status=status.HTTP_200_OK,
        )


class ProviderBusinessProfileView(APIView):
    permission_classes = [IsAuthenticated, IsProvider]

    def _get_provider_profile(self, user):
        user_profile = get_user_profile(user)
        obj, _ = ProviderProfile.objects.get_or_create(
            user=user,
            defaults={
                'business_name': user.username,
                'service_area': user_profile.area if user_profile else '',
                'service_pincodes': user_profile.pincode if user_profile else '',
                'is_verified': bool(user_profile and user_profile.status == UserProfile.STATUS_ACTIVE),
            },
        )
        return obj

    def get(self, request):
        pp = self._get_provider_profile(request.user)
        return Response(ProviderProfileSerializer(pp).data, status=status.HTTP_200_OK)

    def put(self, request):
        pp = self._get_provider_profile(request.user)
        serializer = ProviderProfileSerializer(pp, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        pp = self._get_provider_profile(request.user)
        serializer = ProviderProfileSerializer(pp, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


class ProviderEarningsView(APIView):
    permission_classes = [IsAuthenticated, IsProvider]

    def get(self, request):
        paid_payments = Payment.objects.select_related(
            'booking', 'booking__service', 'customer'
        ).filter(
            booking__provider=request.user,
            payment_status=Payment.STATUS_PAID,
        ).order_by('-created_at')
        completed_bookings = Booking.objects.select_related(
            'customer', 'provider', 'service', 'worker'
        ).filter(
            provider=request.user,
            booking_status=Booking.STATUS_COMPLETED,
        ).order_by('-updated_at')
        total_earnings = paid_payments.aggregate(total=Sum('amount'))['total'] or 0

        return Response(
            {
                'total_earnings': total_earnings,
                'payments': PaymentSerializer(paid_payments, many=True).data,
                'completed_bookings': BookingSerializer(completed_bookings, many=True).data,
            },
            status=status.HTTP_200_OK,
        )


class WorkerListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsProvider | IsAdmin]

    def get(self, request):
        profile = get_user_profile(request.user)
        qs = Worker.objects.select_related('provider').all()
        if profile.role != UserProfile.ROLE_ADMIN:
            qs = qs.filter(provider=request.user)
        active_only = request.query_params.get('is_active')
        if active_only is not None:
            qs = qs.filter(is_active=active_only.lower() in ('true', '1', 'yes'))
        return Response(WorkerSerializer(qs.order_by('-created_at'), many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        profile = get_user_profile(request.user)
        if profile.role != UserProfile.ROLE_PROVIDER:
            return Response(
                {'detail': 'Only providers can add workers.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = WorkerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Always derive ownership from authenticated provider.
        worker = serializer.save(provider=request.user)
        return Response(WorkerSerializer(worker).data, status=status.HTTP_201_CREATED)


class WorkerDetailView(APIView):
    permission_classes = [IsAuthenticated, IsProvider | IsAdmin, IsAdminOrProviderOwner]

    def _get_object(self, request, pk):
        worker = get_object_or_404(Worker.objects.select_related('provider'), pk=pk)
        self.check_object_permissions(request, worker)
        return worker

    def get(self, request, pk):
        worker = self._get_object(request, pk)
        return Response(WorkerSerializer(worker).data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        worker = self._get_object(request, pk)
        serializer = WorkerSerializer(worker, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        worker = self._get_object(request, pk)
        serializer = WorkerSerializer(worker, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        worker = self._get_object(request, pk)
        worker.is_active = False
        worker.availability = Worker.AVAILABILITY_INACTIVE
        worker.save(update_fields=['is_active', 'availability', 'updated_at'])
        return Response(
            {'message': 'Worker deactivated successfully.'},
            status=status.HTTP_200_OK,
        )


# ---------------------------------------------------------------------------
# Customer Dashboard View
# ---------------------------------------------------------------------------

class CustomerDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    def get(self, request):
        bookings = Booking.objects.select_related(
            'customer', 'provider', 'service', 'worker'
        ).filter(customer=request.user).order_by('-created_at')
        return Response(
            {
                'stats': {
                    'total_bookings': bookings.count(),
                    'active_bookings': bookings.exclude(
                        booking_status__in=[Booking.STATUS_COMPLETED, Booking.STATUS_REJECTED, Booking.STATUS_CANCELLED]
                    ).count(),
                    'completed_bookings': bookings.filter(booking_status=Booking.STATUS_COMPLETED).count(),
                    'unpaid_bookings': bookings.filter(payment_status=Booking.PAYMENT_UNPAID).exclude(
                        booking_status__in=[Booking.STATUS_REJECTED, Booking.STATUS_CANCELLED]
                    ).count(),
                    'reviews_submitted': Review.objects.filter(customer=request.user).count(),
                },
                'recent_bookings': BookingSerializer(bookings[:5], many=True).data,
            },
            status=status.HTTP_200_OK,
        )


# ---------------------------------------------------------------------------
# Service Views
# ---------------------------------------------------------------------------

class ServiceListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), (IsProvider | IsAdmin)()]
        return [IsAuthenticated(), IsActiveUser()]

    def get(self, request):
        profile = get_user_profile(request.user)
        qs = Service.objects.select_related('provider', 'provider__profile', 'provider__provider_profile')

        mine = request.query_params.get('mine')
        if profile.role == UserProfile.ROLE_ADMIN:
            pass
        elif profile.role == UserProfile.ROLE_PROVIDER and mine and mine.lower() in ('true', '1', 'yes'):
            qs = qs.filter(provider=request.user)
        else:
            qs = qs.filter(is_active=True, provider__profile__status=UserProfile.STATUS_ACTIVE)

        search = request.query_params.get('search')
        category = request.query_params.get('category')
        area = request.query_params.get('area')
        provider_id = request.query_params.get('provider_id')

        if search:
            qs = qs.filter(
                Q(name__icontains=search)
                | Q(description__icontains=search)
                | Q(category__icontains=search)
            )
        if category:
            qs = qs.filter(category__iexact=category)
        if area:
            qs = qs.filter(
                Q(service_area__icontains=area) | Q(provider__profile__area__icontains=area)
            )
        if provider_id:
            qs = qs.filter(provider_id=provider_id)

        return Response(
            ServiceSerializer(qs.order_by('-created_at'), many=True).data,
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        profile = get_user_profile(request.user)
        serializer = ServiceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if profile.role == UserProfile.ROLE_ADMIN:
            provider_id = serializer.validated_data.pop('provider_id', None)
            if not provider_id:
                return Response(
                    {'provider_id': 'Admin must specify an active provider_id.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            provider = get_object_or_404(
                User.objects.select_related('profile'),
                id=provider_id,
                profile__role=UserProfile.ROLE_PROVIDER,
                profile__status=UserProfile.STATUS_ACTIVE,
            )
        else:
            # Never trust provider_id sent by a provider.
            serializer.validated_data.pop('provider_id', None)
            provider = request.user

        service = serializer.save(provider=provider)
        return Response(ServiceSerializer(service).data, status=status.HTTP_201_CREATED)


class ServiceDetailView(APIView):
    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [IsAuthenticated(), (IsProvider | IsAdmin)(), IsAdminOrProviderOwner()]
        return [IsAuthenticated(), IsActiveUser()]

    def _get_object(self, request, pk):
        service = get_object_or_404(
            Service.objects.select_related('provider', 'provider__profile', 'provider__provider_profile'),
            pk=pk,
        )
        self.check_object_permissions(request, service)
        return service

    def get(self, request, pk):
        service = self._get_object(request, pk)
        profile = get_user_profile(request.user)
        if not service.is_active and profile.role != UserProfile.ROLE_ADMIN and service.provider_id != request.user.id:
            return Response(
                {'detail': 'This service is not available.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        return Response(ServiceSerializer(service).data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        service = self._get_object(request, pk)
        serializer = ServiceSerializer(service, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.validated_data.pop('provider_id', None)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        service = self._get_object(request, pk)
        serializer = ServiceSerializer(service, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.validated_data.pop('provider_id', None)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        service = self._get_object(request, pk)
        if service.bookings.exists():
            service.is_active = False
            service.save(update_fields=['is_active', 'updated_at'])
            return Response(
                {'message': 'Service has existing bookings and was deactivated.'},
                status=status.HTTP_200_OK,
            )
        service.delete()
        return Response({'message': 'Service deleted successfully.'}, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# Booking Views
# ---------------------------------------------------------------------------

class BookingListCreateView(APIView):
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsCustomer()]
        return [IsAuthenticated(), IsActiveUser()]

    def get(self, request):
        profile = get_user_profile(request.user)
        qs = Booking.objects.select_related('customer', 'provider', 'service', 'worker')
        if profile.role == UserProfile.ROLE_ADMIN:
            pass
        elif profile.role == UserProfile.ROLE_PROVIDER:
            qs = qs.filter(provider=request.user)
        else:
            qs = qs.filter(customer=request.user)

        status_filter = request.query_params.get('status')
        if status_filter:
            qs = qs.filter(booking_status=status_filter)

        return Response(
            BookingSerializer(qs.order_by('-created_at'), many=True).data,
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        serializer = BookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = serializer.validated_data['service']
        # Derive ownership and pricing strictly on the backend.
        booking = serializer.save(
            customer=request.user,
            provider=service.provider,
            amount=service.base_price,
            booking_status=Booking.STATUS_PENDING,
            payment_status=Booking.PAYMENT_UNPAID,
        )
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class BookingDetailView(APIView):
    permission_classes = [IsAuthenticated, IsActiveUser, IsAdminOrParticipant]

    def get(self, request, pk):
        booking = get_object_or_404(
            Booking.objects.select_related('customer', 'provider', 'service', 'worker'),
            pk=pk,
        )
        self.check_object_permissions(request, booking)
        return Response(BookingSerializer(booking).data, status=status.HTTP_200_OK)


class BookingAcceptView(APIView):
    permission_classes = [IsAuthenticated, IsProvider, IsAdminOrProviderOwner]

    def patch(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk)
        self.check_object_permissions(request, booking)
        if booking.booking_status not in (Booking.STATUS_PENDING, Booking.STATUS_TRANSFERRED):
            return Response(
                {'detail': f'Cannot accept booking in {booking.booking_status} status.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        booking.booking_status = Booking.STATUS_ACCEPTED
        booking.rejection_reason = ''
        booking.save(update_fields=['booking_status', 'rejection_reason', 'updated_at'])
        return Response(BookingSerializer(booking).data, status=status.HTTP_200_OK)


class BookingRejectView(APIView):
    permission_classes = [IsAuthenticated, IsProvider, IsAdminOrProviderOwner]

    def patch(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk)
        self.check_object_permissions(request, booking)
        if booking.booking_status not in (Booking.STATUS_PENDING, Booking.STATUS_TRANSFERRED):
            return Response(
                {'detail': f'Cannot reject booking in {booking.booking_status} status.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = BookingRejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking.booking_status = Booking.STATUS_REJECTED
        booking.rejection_reason = serializer.validated_data.get('reason', '')
        booking.save(update_fields=['booking_status', 'rejection_reason', 'updated_at'])
        return Response(BookingSerializer(booking).data, status=status.HTTP_200_OK)


class BookingAssignWorkerView(APIView):
    permission_classes = [IsAuthenticated, IsProvider, IsAdminOrProviderOwner]

    @transaction.atomic
    def patch(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk)
        self.check_object_permissions(request, booking)
        if booking.booking_status not in (
            Booking.STATUS_ACCEPTED,
            Booking.STATUS_ASSIGNED,
            Booking.STATUS_SCHEDULED,
        ):
            return Response(
                {'detail': f'Cannot assign a worker when booking is {booking.booking_status}.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = BookingAssignWorkerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        worker = get_object_or_404(Worker, pk=serializer.validated_data['worker_id'])
        if worker.provider_id != request.user.id:
            return Response(
                {'detail': 'You cannot allocate another provider\'s worker.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        if not worker.is_active:
            return Response(
                {'detail': 'This worker is inactive.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if worker.availability != Worker.AVAILABILITY_AVAILABLE and booking.worker_id != worker.id:
            return Response(
                {'detail': 'This worker is currently busy.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if booking.worker_id and booking.worker_id != worker.id:
            prev_worker = booking.worker
            prev_worker.availability = Worker.AVAILABILITY_AVAILABLE
            prev_worker.save(update_fields=['availability', 'updated_at'])

        worker.availability = Worker.AVAILABILITY_BUSY
        worker.save(update_fields=['availability', 'updated_at'])

        booking.worker = worker
        if 'confirmed_date' in serializer.validated_data:
            booking.confirmed_date = serializer.validated_data['confirmed_date']
        if 'confirmed_time' in serializer.validated_data:
            booking.confirmed_time = serializer.validated_data['confirmed_time']
        booking.booking_status = (
            Booking.STATUS_SCHEDULED
            if booking.confirmed_date and booking.confirmed_time
            else Booking.STATUS_ASSIGNED
        )
        booking.save()
        return Response(BookingSerializer(booking).data, status=status.HTTP_200_OK)


class BookingProgressView(APIView):
    permission_classes = [IsAuthenticated, IsProvider, IsAdminOrProviderOwner]

    def patch(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk)
        self.check_object_permissions(request, booking)
        if booking.booking_status in (
            Booking.STATUS_PENDING,
            Booking.STATUS_REJECTED,
            Booking.STATUS_CANCELLED,
            Booking.STATUS_COMPLETED,
        ):
            return Response(
                {'detail': f'Cannot update progress for booking in {booking.booking_status} status.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = BookingProgressSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if 'confirmed_date' in data:
            booking.confirmed_date = data['confirmed_date']
        if 'confirmed_time' in data:
            booking.confirmed_time = data['confirmed_time']
        if 'progress_notes' in data:
            booking.progress_notes = data['progress_notes']
        if 'booking_status' in data:
            booking.booking_status = data['booking_status']
        booking.save()
        return Response(BookingSerializer(booking).data, status=status.HTTP_200_OK)


class BookingCompleteView(APIView):
    permission_classes = [IsAuthenticated, IsProvider, IsAdminOrProviderOwner]

    @transaction.atomic
    def patch(self, request, pk):
        booking = get_object_or_404(Booking.objects.select_related('worker'), pk=pk)
        self.check_object_permissions(request, booking)
        if booking.booking_status in (
            Booking.STATUS_PENDING,
            Booking.STATUS_REJECTED,
            Booking.STATUS_CANCELLED,
            Booking.STATUS_COMPLETED,
        ):
            return Response(
                {'detail': f'Cannot complete booking in {booking.booking_status} status.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        booking.booking_status = Booking.STATUS_COMPLETED
        booking.save(update_fields=['booking_status', 'updated_at'])

        if booking.worker:
            booking.worker.availability = Worker.AVAILABILITY_AVAILABLE
            booking.worker.save(update_fields=['availability', 'updated_at'])

        return Response(BookingSerializer(booking).data, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# Payment Views
# ---------------------------------------------------------------------------

class PaymentListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsCustomer()]
        return [IsAuthenticated(), IsActiveUser()]

    def get(self, request):
        profile = get_user_profile(request.user)
        qs = Payment.objects.select_related('booking', 'booking__service', 'customer')
        if profile.role == UserProfile.ROLE_ADMIN:
            pass
        elif profile.role == UserProfile.ROLE_PROVIDER:
            qs = qs.filter(booking__provider=request.user)
        else:
            qs = qs.filter(customer=request.user)
        return Response(PaymentSerializer(qs.order_by('-created_at'), many=True).data, status=status.HTTP_200_OK)

    @transaction.atomic
    def post(self, request):
        serializer = PaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.validated_data['booking']

        if booking.customer_id != request.user.id:
            return Response(
                {'detail': 'You can only pay for your own bookings.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        if booking.payment_status == Booking.PAYMENT_PAID:
            return Response(
                {'detail': 'This booking has already been paid.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if booking.booking_status in (Booking.STATUS_REJECTED, Booking.STATUS_CANCELLED):
            return Response(
                {'detail': 'Cannot pay for a rejected or cancelled booking.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment = serializer.save(
            customer=request.user,
            amount=booking.amount,
            gateway_order_id=f'ORD-{uuid.uuid4().hex[:12].upper()}',
            transaction_id=f'TXN-{uuid.uuid4().hex[:12].upper()}',
            payment_status=Payment.STATUS_PAID,
        )
        booking.payment_status = Booking.PAYMENT_PAID
        booking.save(update_fields=['payment_status', 'updated_at'])
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class PaymentDetailView(APIView):
    permission_classes = [IsAuthenticated, IsActiveUser]

    def get(self, request, pk):
        payment = get_object_or_404(
            Payment.objects.select_related('booking', 'booking__service', 'customer'),
            pk=pk,
        )
        profile = get_user_profile(request.user)
        is_allowed = (
            profile.role == UserProfile.ROLE_ADMIN
            or payment.customer_id == request.user.id
            or payment.booking.provider_id == request.user.id
        )
        if not is_allowed:
            return Response(
                {'detail': 'You do not have permission to view this payment.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# Review Views
# ---------------------------------------------------------------------------

class ReviewListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsCustomer()]
        return [IsAuthenticated(), IsActiveUser()]

    def get(self, request):
        profile = get_user_profile(request.user)
        qs = Review.objects.select_related('booking', 'booking__service', 'customer', 'provider')
        if profile.role == UserProfile.ROLE_ADMIN:
            pass
        elif profile.role == UserProfile.ROLE_PROVIDER:
            qs = qs.filter(provider=request.user)
        else:
            qs = qs.filter(customer=request.user)
        return Response(ReviewSerializer(qs.order_by('-created_at'), many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.validated_data['booking']

        if booking.customer_id != request.user.id:
            return Response(
                {'detail': 'You can only review your own bookings.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        if booking.booking_status != Booking.STATUS_COMPLETED:
            return Response(
                {'detail': 'Reviews can only be submitted for completed bookings.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if Review.objects.filter(booking=booking).exists():
            return Response(
                {'detail': 'A review has already been submitted for this booking.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        review = serializer.save(
            customer=request.user,
            provider=booking.provider,
        )
        return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)


class ReviewDetailView(APIView):
    permission_classes = [IsAuthenticated, IsActiveUser]

    def get(self, request, pk):
        review = get_object_or_404(
            Review.objects.select_related('booking', 'booking__service', 'customer', 'provider'),
            pk=pk,
        )
        profile = get_user_profile(request.user)
        is_allowed = (
            profile.role == UserProfile.ROLE_ADMIN
            or review.customer_id == request.user.id
            or review.provider_id == request.user.id
        )
        if not is_allowed:
            return Response(
                {'detail': 'You do not have permission to view this review.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        return Response(ReviewSerializer(review).data, status=status.HTTP_200_OK)
