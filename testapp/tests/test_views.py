import time
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json
from datetime import datetime, timezone

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user) # Authenticate the client

    def test_get_calculation_list(self):
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_post_valid_calculation(self):
        url = reverse('calculation-list')
        data = {'operand1': 10.0, 'operand2': 5.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.result, 15.0)

    def test_post_invalid_calculation_division_by_zero(self):
        url = reverse('calculation-list')
        data = {'operand1': 10.0, 'operand2': 0.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Cannot divide by zero.", response.data['non_field_errors'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_get_calculation_detail(self):
        calculation = Calculation.objects.create(operand1=5.0, operand2=3.0, operation='subtract', result=2.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['operand1'], 5.0)
        self.assertEqual(response.data['operand2'], 3.0)
        self.assertEqual(response.data['operation'], 'subtract')
        self.assertEqual(response.data['result'], 2.0)

    def test_delete_calculation(self):
        calculation = Calculation.objects.create(operand1=5.0, operand2=3.0, operation='subtract', result=2.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_get_calculation_detail_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})  # Non-existent PK
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_calculation_not_found(self):
         url = reverse('calculation-detail', kwargs={'pk': 999})  # Non-existent PK
         response = self.client.delete(url)
         self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_arithmetic_operations_maintain_floating_point_precision_addition(self):
        url = reverse('calculation-list')
        data = {'operand1': 0.1, 'operand2': 0.2, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.30000000000000004)

    def test_arithmetic_operations_maintain_floating_point_precision_chained(self):
        url = reverse('calculation-list')

        data_divide = {'operand1': 1.0, 'operand2': 3.0, 'operation': 'divide'}
        response_divide = self.client.post(url, data_divide, format='json')
        self.assertEqual(response_divide.status_code, status.HTTP_201_CREATED)
        result_divide = response_divide.data['result']

        data_multiply = {'operand1': result_divide, 'operand2': 3.0, 'operation': 'multiply'}
        response_multiply = self.client.post(url, data_multiply, format='json')
        self.assertEqual(response_multiply.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response_multiply.data['result'], 0.9999999999999999)

    def test_reject_non_numeric_input(self):
        url = reverse('calculation-list')
        data = {'operand1': "invalid_text", 'operand2': 10.5, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("A valid number is required.", response.data['operand1'])

    def test_reject_division_by_zero(self):
        url = reverse('calculation-list')
        data = {'operand1': 50.0, 'operand2': 0.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Cannot divide by zero.", response.data['non_field_errors'])

    def test_arithmetic_operation_latency_check(self):
        url = reverse('calculation-list')
        data = {'operand1': 10, 'operand2': 20, 'operation': 'add'}
        start_time = time.time()
        response = self.client.post(url, data, format='json')
        end_time = time.time()
        response_time = (end_time - start_time) * 1000  # in milliseconds

        self.assertEqual(response.status_code, status.HTTP_201_CREATED) # Changed from 200 OK to 201 CREATED
        self.assertEqual(response.data['result'], 30.0)
        self.assertLess(response_time, 1000)

    def test_recovers_from_invalid_request(self):
        url = reverse('calculation-list')
        data = {'operand1': "not a number", 'operand2': 20, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        data = {'operand1': 10, 'operand2': 20, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 30.0)