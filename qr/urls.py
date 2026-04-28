from django.urls import path

from .views import download_qr, home


urlpatterns = [
    path('', home, name='home'),
    path('telecharger/', download_qr, name='download_qr'),
]
