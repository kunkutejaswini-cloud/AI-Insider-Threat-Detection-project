from django.contrib import admin
from django.http import HttpResponse
from django.urls import path, include

def test(request):
    return HttpResponse("Prediction Route Working!")

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('dashboard.urls')),
    path('employees/', include('employees.urls')),
    path('activity/', include('activity.urls')),
    path('alerts/', include('alerts.urls')),
    path('prediction/', include('detection.urls')),
     path('reports/', include('reports.urls')),
    path('accounts/', include('accounts.urls')),
    path('analytics/', include('analytics.urls')),

    # Temporary test
    
]