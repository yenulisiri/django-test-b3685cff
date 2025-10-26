from django.db import models
from django.contrib.auth.models import User

class Calculation(models.Model):
    """
    Represents a single calculation operation.
    """
    operand1 = models.FloatField()
    operand2 = models.FloatField()
    operation = models.CharField(max_length=10, choices=[
        ('add', 'Addition'),
        ('subtract', 'Subtraction'),
        ('multiply', 'Multiplication'),
        ('divide', 'Division'),
    ])
    result = models.FloatField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.operand1} {self.operation} {self.operand2} = {self.result}"