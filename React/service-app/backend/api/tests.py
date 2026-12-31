from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Booking, Payment, Review, Service, UserProfile, Worker
from .serializers import get_tokens_for_user


class AuthAPITests(APITestCase):
    def setUp(self):
        self.register_url = reverse('auth-register')
        self.login_url = reverse('auth-login')
        self.refresh_url = reverse('auth-token-refresh')
        self.profile_url = reverse('auth-profile')
        self.valid_payload = {
            'username': 'johndoe',
            'email': 'john@example.com',
            'password': 'StrongPassword123!',
            'home_address': '123 Main Street, Apt 4B',
            'contact': '9876543210',
            'area': 'Navrangpura',
            'pincode': '380009',
        }

    def test_register_customer_success(self):
        response = self.client.post(self.register_url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('tokens', response.data)
        self.assertIn('access', response.data['tokens'])
        self.assertIn('refresh', response.data['tokens'])
        user_data = response.data['user']
        self.assertEqual(user_data['username'], 'johndoe')
        self.assertEqual(user_data['email'], 'john@example.com')
        self.assertEqual(user_data['home_address'], '123 Main Street, Apt 4B')
        self.assertEqual(user_data['contact'], '9876543210')
        self.assertEqual(user_data['area'], 'Navrangpura')
        self.assertEqual(user_data['pincode'], '380009')
        self.assertEqual(user_data['role'], UserProfile.ROLE_CUSTOMER)
        self.assertEqual(user_data['status'], UserProfile.STATUS_ACTIVE)

        user = User.objects.get(username='johndoe')
        self.assertTrue(user.check_password('StrongPassword123!'))
        self.assertEqual(UserProfile.objects.filter(user=user).count(), 1)

    def test_register_provider_sets_pending_status(self):
        payload = {**self.valid_payload, 'role': 'provider', 'business_name': 'John Plumbing'}
        response = self.client.post(self.register_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['user']['role'], UserProfile.ROLE_PROVIDER)
        self.assertEqual(response.data['user']['status'], UserProfile.STATUS_PENDING)

    def test_register_rejects_admin_role(self):
        payload = {**self.valid_payload, 'role': 'admin'}
        response = self.client.post(self.register_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('role', response.data)

    def test_register_rejects_duplicate_email_and_username(self):
        self.client.post(self.register_url, self.valid_payload, format='json')
        response = self.client.post(self.register_url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)
        self.assertIn('email', response.data)

    def test_register_validates_contact_and_pincode(self):
        payload = {**self.valid_payload, 'contact': '12345', 'pincode': '3800'}
        response = self.client.post(self.register_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('contact', response.data)
        self.assertIn('pincode', response.data)

    def test_login_response_format_and_protected_profile(self):
        self.client.post(self.register_url, self.valid_payload, format='json')

        unauth_response = self.client.get(self.profile_url)
        self.assertEqual(unauth_response.status_code, status.HTTP_401_UNAUTHORIZED)

        login_response = self.client.post(
            self.login_url,
            {'email': 'JOHN@example.com', 'password': 'StrongPassword123!'},
            format='json',
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertEqual(set(login_response.data.keys()), {'access', 'refresh', 'user'})
        self.assertEqual(
            set(login_response.data['user'].keys()),
            {'id', 'username', 'email', 'role', 'status'},
        )
        self.assertEqual(login_response.data['user']['username'], 'johndoe')
        self.assertEqual(login_response.data['user']['email'], 'john@example.com')
        self.assertEqual(login_response.data['user']['role'], UserProfile.ROLE_CUSTOMER)
        self.assertEqual(login_response.data['user']['status'], UserProfile.STATUS_ACTIVE)

        access = login_response.data['access']
        refresh = login_response.data['refresh']

        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        profile_response = self.client.get(self.profile_url)
        self.assertEqual(profile_response.status_code, status.HTTP_200_OK)
        self.assertEqual(profile_response.data['user']['email'], 'john@example.com')
        self.assertEqual(profile_response.data['user']['home_address'], '123 Main Street, Apt 4B')
        self.assertEqual(profile_response.data['user']['pincode'], '380009')

        self.client.credentials()
        refresh_response = self.client.post(self.refresh_url, {'refresh': refresh}, format='json')
        self.assertEqual(refresh_response.status_code, status.HTTP_200_OK)
        self.assertIn('access', refresh_response.data)

    def test_login_invalid_password(self):
        self.client.post(self.register_url, self.valid_payload, format='json')
        response = self.client.post(
            self.login_url,
            {'email': 'john@example.com', 'password': 'WrongPassword!'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_inactive_profile_rejected(self):
        self.client.post(self.register_url, self.valid_payload, format='json')
        profile = UserProfile.objects.get(user__email='john@example.com')
        profile.status = UserProfile.STATUS_INACTIVE
        profile.save()

        response = self.client.post(
            self.login_url,
            {'email': 'john@example.com', 'password': 'StrongPassword123!'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_profile_update_blocks_role_and_status_changes(self):
        self.client.post(self.register_url, self.valid_payload, format='json')
        user = User.objects.get(username='johndoe')
        self.auth(user)

        resp_role = self.client.patch(
            self.profile_url, {'role': UserProfile.ROLE_ADMIN}, format='json'
        )
        self.assertEqual(resp_role.status_code, status.HTTP_400_BAD_REQUEST)

        resp_status = self.client.patch(
            self.profile_url, {'status': UserProfile.STATUS_INACTIVE}, format='json'
        )
        self.assertEqual(resp_status.status_code, status.HTTP_400_BAD_REQUEST)

        resp_ok = self.client.patch(
            self.profile_url, {'area': 'Satellite'}, format='json'
        )
        self.assertEqual(resp_ok.status_code, status.HTTP_200_OK)
        user.profile.refresh_from_db()
        self.assertEqual(user.profile.area, 'Satellite')
        self.assertEqual(user.profile.role, UserProfile.ROLE_CUSTOMER)
        self.assertEqual(user.profile.status, UserProfile.STATUS_ACTIVE)

    def test_auto_profile_signal_for_superuser_and_regular_user(self):
        su = User.objects.create_superuser('supertest', 'su@example.com', 'StrongPass123!')
        self.assertTrue(hasattr(su, 'profile'))
        self.assertEqual(su.profile.role, UserProfile.ROLE_ADMIN)
        self.assertEqual(su.profile.status, UserProfile.STATUS_ACTIVE)

        regular = User.objects.create_user('regtest', 'reg@example.com', 'StrongPass123!')
        self.assertTrue(hasattr(regular, 'profile'))
        self.assertEqual(regular.profile.role, UserProfile.ROLE_CUSTOMER)
        self.assertEqual(regular.profile.status, UserProfile.STATUS_ACTIVE)

    def auth(self, user):
        token = get_tokens_for_user(user)['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')


class RBACAPITests(APITestCase):
    def setUp(self):
        self.admin = self._make_user('adminuser', 'admin@test.com', UserProfile.ROLE_ADMIN, UserProfile.STATUS_ACTIVE)
        self.provider1 = self._make_user('prov1', 'prov1@test.com', UserProfile.ROLE_PROVIDER, UserProfile.STATUS_ACTIVE)
        self.provider2 = self._make_user('prov2', 'prov2@test.com', UserProfile.ROLE_PROVIDER, UserProfile.STATUS_ACTIVE)
        self.pending_provider = self._make_user('provpending', 'pending@test.com', UserProfile.ROLE_PROVIDER, UserProfile.STATUS_PENDING)
        self.inactive_provider = self._make_user('provinactive', 'inactive@test.com', UserProfile.ROLE_PROVIDER, UserProfile.STATUS_INACTIVE)
        self.customer1 = self._make_user('cust1', 'cust1@test.com', UserProfile.ROLE_CUSTOMER, UserProfile.STATUS_ACTIVE)
        self.customer2 = self._make_user('cust2', 'cust2@test.com', UserProfile.ROLE_CUSTOMER, UserProfile.STATUS_ACTIVE)

        self.service1 = Service.objects.create(
            provider=self.provider1,
            name='Pipe Repair',
            category='Plumbing',
            description='Fix leaking pipes',
            base_price='500.00',
            service_area='Navrangpura',
        )
        self.service2 = Service.objects.create(
            provider=self.provider2,
            name='Wiring Fix',
            category='Electrician',
            description='Fix switches',
            base_price='700.00',
            service_area='Satellite',
        )
        self.worker1 = Worker.objects.create(
            provider=self.provider1,
            name='Raju',
            phone='9876500001',
            skill='Plumber',
            experience=3,
        )
        self.worker2 = Worker.objects.create(
            provider=self.provider2,
            name='Shyam',
            phone='9876500002',
            skill='Electrician',
            experience=4,
        )
        self.booking1 = Booking.objects.create(
            customer=self.customer1,
            provider=self.provider1,
            service=self.service1,
            address='123 Street',
            description='Kitchen leak',
            amount=self.service1.base_price,
        )

    def _make_user(self, username, email, role, profile_status):
        user = User.objects.create_user(username=username, email=email, password='StrongPassword123!')
        user.profile.role = role
        user.profile.status = profile_status
        user.profile.contact = '9876543210'
        user.profile.home_address = 'Test address'
        user.profile.area = 'Navrangpura'
        user.profile.pincode = '380009'
        user.profile.save()
        return user

    def _auth(self, user):
        token = get_tokens_for_user(user)['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    # --- Required 10-scenario matrix ---

    def test_admin_accessing_admin_api_allowed(self):
        self._auth(self.admin)
        resp = self.client.get(reverse('admin-dashboard'))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn('stats', resp.data)

    def test_provider_accessing_admin_api_forbidden(self):
        self._auth(self.provider1)
        resp = self.client.get(reverse('admin-dashboard'))
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_customer_accessing_provider_api_forbidden(self):
        self._auth(self.customer1)
        resp = self.client.get(reverse('provider-dashboard'))
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_active_provider_accessing_provider_api_allowed(self):
        self._auth(self.provider1)
        resp = self.client.get(reverse('provider-dashboard'))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn('stats', resp.data)

    def test_pending_provider_accessing_provider_api_forbidden(self):
        self._auth(self.pending_provider)
        self.assertEqual(self.client.get(reverse('provider-dashboard')).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get(reverse('worker-list-create')).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get(reverse('service-list-create')).status_code, status.HTTP_403_FORBIDDEN)

    def test_inactive_provider_accessing_provider_api_forbidden(self):
        self._auth(self.inactive_provider)
        self.assertEqual(self.client.get(reverse('provider-dashboard')).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get(reverse('worker-list-create')).status_code, status.HTTP_403_FORBIDDEN)

    def test_customer_accessing_own_booking_allowed(self):
        self._auth(self.customer1)
        resp = self.client.get(reverse('booking-detail', args=[self.booking1.id]))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['id'], self.booking1.id)

    def test_customer_accessing_another_customers_booking_forbidden(self):
        self._auth(self.customer2)
        resp = self.client.get(reverse('booking-detail', args=[self.booking1.id]))
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_provider_accessing_another_providers_workers_forbidden(self):
        self._auth(self.provider1)
        resp_get = self.client.get(reverse('worker-detail', args=[self.worker2.id]))
        resp_patch = self.client.patch(
            reverse('worker-detail', args=[self.worker2.id]), {'name': 'Hacked'}, format='json'
        )
        resp_delete = self.client.delete(reverse('worker-detail', args=[self.worker2.id]))
        self.assertEqual(resp_get.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(resp_patch.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(resp_delete.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_request_unauthorized(self):
        self.client.credentials()
        self.assertEqual(self.client.get(reverse('admin-dashboard')).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get(reverse('provider-dashboard')).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get(reverse('customer-dashboard')).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get(reverse('booking-list-create')).status_code, status.HTTP_401_UNAUTHORIZED)

    # --- Additional RBAC, Ownership & Workflow tests ---

    def test_missing_user_profile_handled_safely(self):
        orphan = User.objects.create_user('orphan', 'orphan@test.com', 'StrongPassword123!')
        token = get_tokens_for_user(orphan)['access']
        # Simulate legacy DB user missing its profile row.
        UserProfile.objects.filter(user=orphan).delete()
        orphan.refresh_from_db()

        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        self.assertEqual(self.client.get(reverse('admin-dashboard')).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get(reverse('provider-dashboard')).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get(reverse('customer-dashboard')).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get(reverse('service-list-create')).status_code, status.HTTP_403_FORBIDDEN)

    def test_provider_approval_and_rejection_workflow(self):
        self._auth(self.admin)

        pending_resp = self.client.get(reverse('admin-providers-pending'))
        self.assertEqual(pending_resp.status_code, status.HTTP_200_OK)
        pending_ids = [item['id'] for item in pending_resp.data]
        self.assertIn(self.pending_provider.id, pending_ids)

        approve_resp = self.client.patch(reverse('admin-provider-approve', args=[self.pending_provider.id]))
        self.assertEqual(approve_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(approve_resp.data['user']['status'], UserProfile.STATUS_ACTIVE)

        self._auth(self.pending_provider)
        self.assertEqual(self.client.get(reverse('provider-dashboard')).status_code, status.HTTP_200_OK)

        self._auth(self.admin)
        reject_resp = self.client.patch(
            reverse('admin-provider-reject', args=[self.pending_provider.id]),
            {'reason': 'Incomplete docs'},
            format='json',
        )
        self.assertEqual(reject_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(reject_resp.data['user']['status'], UserProfile.STATUS_INACTIVE)

        self._auth(self.pending_provider)
        self.assertEqual(self.client.get(reverse('provider-dashboard')).status_code, status.HTTP_403_FORBIDDEN)

    def test_ownership_derived_server_side_and_full_booking_flow(self):
        # Customer creates booking; spoofed customer/provider/amount fields are ignored.
        self._auth(self.customer1)
        image = SimpleUploadedFile('leak.png', b'\x89PNG\r\n\x1a\nfake', content_type='image/png')
        create_resp = self.client.post(
            reverse('booking-list-create'),
            {
                'service': self.service1.id,
                'customer': self.customer2.id,
                'provider': self.provider2.id,
                'amount': '1.00',
                'address': '45 MG Road',
                'description': 'Tap leakage',
                'image': image,
            },
            format='multipart',
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        booking_id = create_resp.data['id']
        self.assertEqual(create_resp.data['customer'], self.customer1.id)
        self.assertEqual(create_resp.data['provider'], self.provider1.id)
        self.assertEqual(create_resp.data['amount'], '500.00')

        # Other provider cannot accept this booking.
        self._auth(self.provider2)
        self.assertEqual(
            self.client.patch(reverse('booking-accept', args=[booking_id])).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        # Owning provider accepts booking.
        self._auth(self.provider1)
        self.assertEqual(
            self.client.patch(reverse('booking-accept', args=[booking_id])).status_code,
            status.HTTP_200_OK,
        )

        # Provider cannot assign another provider's worker.
        bad_assign = self.client.patch(
            reverse('booking-assign-worker', args=[booking_id]),
            {'worker_id': self.worker2.id},
            format='json',
        )
        self.assertEqual(bad_assign.status_code, status.HTTP_403_FORBIDDEN)

        # Provider assigns own worker & confirms date/time.
        good_assign = self.client.patch(
            reverse('booking-assign-worker', args=[booking_id]),
            {'worker_id': self.worker1.id, 'confirmed_date': '2026-12-30', 'confirmed_time': '10:30:00'},
            format='json',
        )
        self.assertEqual(good_assign.status_code, status.HTTP_200_OK)
        self.assertEqual(good_assign.data['booking_status'], Booking.STATUS_SCHEDULED)

        # Progress & complete.
        self.assertEqual(
            self.client.patch(
                reverse('booking-progress', args=[booking_id]),
                {'booking_status': Booking.STATUS_IN_PROGRESS, 'progress_notes': 'Work started'},
                format='json',
            ).status_code,
            status.HTTP_200_OK,
        )
        # Review before completion must fail.
        self._auth(self.customer1)
        early_review = self.client.post(
            reverse('review-list-create'),
            {'booking': booking_id, 'rating': 5, 'comment': 'Too early'},
            format='json',
        )
        self.assertEqual(early_review.status_code, status.HTTP_400_BAD_REQUEST)

        # Provider completes booking.
        self._auth(self.provider1)
        complete_resp = self.client.patch(reverse('booking-complete', args=[booking_id]))
        self.assertEqual(complete_resp.status_code, status.HTTP_200_OK)
        self.worker1.refresh_from_db()
        self.assertEqual(self.worker1.availability, Worker.AVAILABILITY_AVAILABLE)

        # Other customer cannot pay or review customer1's booking.
        self._auth(self.customer2)
        self.assertEqual(
            self.client.post(reverse('payment-list-create'), {'booking': booking_id}, format='json').status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.post(
                reverse('review-list-create'),
                {'booking': booking_id, 'rating': 5, 'comment': 'Not mine'},
                format='json',
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        # Customer1 pays & reviews.
        self._auth(self.customer1)
        pay_resp = self.client.post(
            reverse('payment-list-create'), {'booking': booking_id}, format='json'
        )
        self.assertEqual(pay_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(pay_resp.data['payment_status'], Payment.STATUS_PAID)
        self.assertEqual(pay_resp.data['amount'], '500.00')

        rev_resp = self.client.post(
            reverse('review-list-create'),
            {'booking': booking_id, 'rating': 5, 'comment': 'Great service!'},
            format='json',
        )
        self.assertEqual(rev_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Review.objects.filter(booking_id=booking_id).count(), 1)

        # Provider1 sees earnings.
        self._auth(self.provider1)
        earnings_resp = self.client.get(reverse('provider-earnings'))
        self.assertEqual(earnings_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(float(earnings_resp.data['total_earnings']), 500.0)

    def test_provider_cannot_modify_other_providers_service(self):
        self._auth(self.provider1)
        resp = self.client.patch(
            reverse('service-detail', args=[self.service2.id]),
            {'name': 'Hijacked'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_transfer_booking(self):
        self._auth(self.admin)
        resp = self.client.patch(
            reverse('admin-booking-transfer', args=[self.booking1.id]),
            {'provider_id': self.provider2.id, 'reason': 'Provider unavailable'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['provider'], self.provider2.id)
        self.assertEqual(resp.data['booking_status'], Booking.STATUS_TRANSFERRED)
