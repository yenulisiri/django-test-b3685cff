from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        data = {
            'operand1': 10.5,
            'operand2': 5.2,
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.operand1, 10.5)
        self.assertEqual(calculation.operand2, 5.2)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 15.7)  # Check calculation result

    def test_serializer_invalid_data_division_by_zero(self):
        data = {
            'operand1': 10.0,
            'operand2': 0.0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Cannot divide by zero.", serializer.errors['non_field_errors'])

    def test_serializer_invalid_data_non_numeric_operand(self):
        data = {
            'operand1': "abc",
            'operand2': 5.0,
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('A valid number is required.', serializer.errors['operand1'])

    def test_serializer_create_addition(self):
        data = {'operand1': 0.1, 'operand2': 0.2, 'operation': 'add'}
        serializer = CalculationSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        calculation = serializer.save()
        self.assertEqual(calculation.result, 0.30000000000000004)

    def test_serializer_create_chained_operations(self):
        data_divide = {'operand1': 1.0, 'operand2': 3.0, 'operation': 'divide'}
        serializer_divide = CalculationSerializer(data=data_divide)
        serializer_divide.is_valid(raise_exception=True)
        calculation_divide = serializer_divide.save()
        
        data_multiply = {'operand1': calculation_divide.result, 'operand2': 3.0, 'operation': 'multiply'}
        serializer_multiply = CalculationSerializer(data=data_multiply)
        serializer_multiply.is_valid(raise_exception=True)
        calculation_multiply = serializer_multiply.save()
        
        self.assertEqual(calculation_multiply.result, 0.9999999999999999)