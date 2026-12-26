from django.urls import path
from . import views

urlpatterns = [

    path(
        '',
        views.conversation_list,
        name='conversation_list'
    ),

    path(
        'start/<int:doctor_id>/',
        views.start_conversation,
        name='start_conversation'
    ),

    path(
        '<int:conversation_id>/',
        views.conversation_detail,
        name='conversation_detail'
    ),

    path(
        '<int:conversation_id>/messages/',
        views.conversation_messages,
        name='conversation_messages'
    ),

]
