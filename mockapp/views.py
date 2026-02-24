from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .permissions import CanReadDocuments, CanReadReports


class DocumentsMockView(APIView):
    permission_classes = [IsAuthenticated, CanReadDocuments]

    def get(self, request):
        data = [
            {"id": 1, "title": "Contract draft"},
            {"id": 2, "title": "Employee policy"},
        ]
        return Response(data)


class ReportsMockView(APIView):
    permission_classes = [IsAuthenticated, CanReadReports]

    def get(self, request):
        data = [
            {"id": 1, "title": "Quarterly sales"},
            {"id": 2, "title": "Security incidents"},
        ]
        return Response(data)
