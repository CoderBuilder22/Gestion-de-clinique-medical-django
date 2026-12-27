from django.contrib import admin
from django.urls import path, include

urlpatterns = [

    path('admin/', admin.site.urls),

    path('', include('core.urls')),
    
    path('doctors/', include('doctors.urls')),

    path('patients/', include('patients.urls')),

    path('appointments/', include('appointments.urls')),

    path('medical-records/', include('medical_records.urls')),

    path('chatbot/', include('chatbot.urls')),

    path('chat/', include('chat.urls')),

    path('notifications/', include('notifications.urls')),
]
