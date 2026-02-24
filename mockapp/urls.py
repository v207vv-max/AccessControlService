from django.urls import path

from .views import DocumentsMockView, ReportsMockView

urlpatterns = [
    path("documents/", DocumentsMockView.as_view(), name="mock-documents"),
    path("reports/", ReportsMockView.as_view(), name="mock-reports"),
]
