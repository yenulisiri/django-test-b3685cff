from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculationAPIView(APIView):
    """
    API endpoint for performing calculations.
    """
    def post(self, request):
        """
        Creates a new calculation.
        """
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        """
        Lists all past calculations.
        """
        calculations = Calculation.objects.all().order_by('-timestamp')
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)

class CalculationDetailAPIView(APIView):
    """
    API endpoint for retrieving, updating, or deleting a single calculation.
    """
    def get_object(self, pk):
        try:
            return Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieves a single calculation.
        """
        calculation = self.get_object(pk)
        if calculation is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = CalculationSerializer(calculation)
        return Response(serializer.data)

    def delete(self, request, pk):
        """
        Deletes a single calculation.
        """
        calculation = self.get_object(pk)
        if calculation is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        calculation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)