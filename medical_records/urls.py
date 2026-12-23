
from django.urls import path
from . import views


urlpatterns = [

    path('', views.medical_record_list, name='medical_record_list'),

    path('add/', views.add_medical_record, name='add_medical_record'),

    path('edit/<int:id>/', views.edit_medical_record, name='edit_medical_record'),

    path('delete/<int:id>/', views.delete_medical_record, name='delete_medical_record'),

    path(
        '<int:record_id>/prescriptions/',
        views.prescription_list,
        name='prescription_list'
    ),

    path(
        '<int:record_id>/prescriptions/add/',
        views.add_prescription,
        name='add_prescription'
    ),

    path(
        '<int:record_id>/prescriptions/edit/<int:id>/',
        views.edit_prescription,
        name='edit_prescription'
    ),

    path(
        '<int:record_id>/prescriptions/delete/<int:id>/',
        views.delete_prescription,
        name='delete_prescription'
    ),
]
