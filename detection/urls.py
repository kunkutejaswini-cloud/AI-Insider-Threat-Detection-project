from django.urls import path
from .views import prediction_page

urlpatterns = [
    path("", prediction_page,name="prediction"),
]