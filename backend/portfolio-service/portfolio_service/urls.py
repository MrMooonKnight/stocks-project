"""
URL configuration for portfolio_service project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('portfolios.urls')),
    path('api/v1/analytics/', include('analytics.urls')),
    path('api/v1/taxation/', include('taxation.urls')),
]



