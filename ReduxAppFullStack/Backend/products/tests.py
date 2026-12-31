from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Product


class ProductAPITests(APITestCase):
    def setUp(self):
        self.list_url = reverse('product-list')
        self.product = Product.objects.create(
            name='Wireless Keyboard',
            description='Compact mechanical keyboard',
            price=Decimal('79.99'),
            stock=15,
            category='Electronics',
        )
        self.detail_url = reverse('product-detail', args=[self.product.id])

    def test_create_product(self):
        payload = {
            'name': 'USB-C Hub',
            'description': '7-in-1 adapter',
            'price': '39.50',
            'stock': 25,
            'category': 'Accessories',
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 2)
        self.assertEqual(response.data['name'], 'USB-C Hub')
        self.assertEqual(response.data['price'], '39.50')

    def test_create_product_validation_errors(self):
        response = self.client.post(
            self.list_url,
            {'name': '   ', 'price': '-10.00', 'stock': 1},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('name', response.data)
        self.assertIn('price', response.data)

    def test_list_products(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Wireless Keyboard')

    def test_retrieve_single_product(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.product.id)
        self.assertEqual(response.data['name'], 'Wireless Keyboard')

    def test_retrieve_nonexistent_product_returns_404(self):
        url = reverse('product-detail', args=[9999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_full_update_product(self):
        payload = {
            'name': 'Mechanical Keyboard Pro',
            'description': 'Upgraded tactile switches',
            'price': '99.99',
            'stock': 10,
            'category': 'Peripherals',
        }
        response = self.client.put(self.detail_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, 'Mechanical Keyboard Pro')
        self.assertEqual(self.product.price, Decimal('99.99'))
        self.assertEqual(self.product.stock, 10)

    def test_partial_update_product(self):
        response = self.client.patch(
            self.detail_url,
            {'price': '69.99', 'stock': 20},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.price, Decimal('69.99'))
        self.assertEqual(self.product.stock, 20)
        self.assertEqual(self.product.name, 'Wireless Keyboard')

    def test_delete_product(self):
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Product.objects.count(), 0)
