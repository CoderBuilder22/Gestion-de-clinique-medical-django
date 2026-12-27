from django.urls import path
from . import views

urlpatterns = [

    path(
        '',
        views.notification_list,
        name='notification_list'
    ),

    path(
        'read/<int:id>/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),

    path(
        'mark-all-read/',
        views.mark_all_read,
        name='mark_all_read'
    ),

    path(
        'delete/<int:id>/',
        views.delete_notification,
        name='delete_notification'
    ),
]
