from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    """
    Serializer for the Calculation model.
    """
    class Meta:
        model = Calculation
        fields = ['id', 'operand1', 'operand2', 'operation', 'result', 'timestamp']
        read_only_fields = ['id', 'result', 'timestamp']

    def validate(self, data):
        """
        Validates the data before creating or updating a Calculation instance.
        """
        if data['operation'] == 'divide' and data['operand2'] == 0:
            raise serializers.ValidationError("Cannot divide by zero.")
        return data

    def create(self, validated_data):
        """
        Overrides the create method to perform the calculation and store the result.
        """
        operand1 = validated_data['operand1']
        operand2 = validated_data['operand2']
        operation = validated_data['operation']

        if operation == 'add':
            result = operand1 + operand2
        elif operation == 'subtract':
            result = operand1 - operand2
        elif operation == 'multiply':
            result = operand1 * operand2
        elif operation == 'divide':
            result = operand1 / operand2
        else:
            raise ValueError("Invalid operation")

        validated_data['result'] = result
        return super().create(validated_data)