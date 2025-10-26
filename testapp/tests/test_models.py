from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_model_creation(self):
        calculation = Calculation.objects.create(
            operand1=10.5,
            operand2=5.2,
            operation='add',
            result=15.7  # Providing a result here, though it will be calculated on creation
        )
        self.assertEqual(calculation.operand1, 10.5)
        self.assertEqual(calculation.operand2, 5.2)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 15.7) # Assert pre-existing value
        self.assertIsNotNone(calculation.timestamp)

    def test_model_string_representation(self):
        calculation = Calculation.objects.create(
            operand1=10.5,
            operand2=5.2,
            operation='add',
            result=15.7
        )
        self.assertEqual(str(calculation), "10.5 add 5.2 = 15.7") # Check str representation

class ModelValidationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_cannot_divide_by_zero_at_model_level(self):
        with self.assertRaises(Exception) as context:
           calculation = Calculation.objects.create(
            operand1=10.0,
            operand2=0.0,
            operation='divide',
            result=None
        )
           calculation.full_clean()
        self.assertTrue('division by zero' in str(context.exception).lower())