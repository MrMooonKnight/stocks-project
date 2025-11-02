from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import TaxationViewSet

router = DefaultRouter()
router.register(r'', TaxationViewSet, basename='taxation')

urlpatterns = router.urls



