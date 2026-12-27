
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.urls import reverse

from core.models import UserProfile
from doctors.models import Doctor
from appointments.models import Appointment

from notifications.utils import create_notification

from .models import Conversation, Message


def get_user_profile(user):

    try:
        return user.profile

    except UserProfile.DoesNotExist:
        raise PermissionDenied("User profile not found.")


def get_conversation_for_user(user, conversation_id):

    profile = get_user_profile(user)

    if profile.role == 'patient' and profile.patient:

        return get_object_or_404(
            Conversation,
            conversation_id=conversation_id,
            patient=profile.patient
        )

    elif profile.role == 'doctor' and profile.doctor:

        return get_object_or_404(
            Conversation,
            conversation_id=conversation_id,
            doctor=profile.doctor
        )

    raise PermissionDenied("You cannot access this conversation.")


def notify_message_recipient(conversation, sender):

    profile = get_user_profile(sender)

    if profile.role == 'doctor':

        patient_profile = getattr(
            conversation.patient,
            'user_profile',
            None
        )

        recipient = (
            patient_profile.user
            if patient_profile else None
        )

    elif profile.role == 'patient':

        doctor_profile = getattr(
            conversation.doctor,
            'user_profile',
            None
        )

        recipient = (
            doctor_profile.user
            if doctor_profile else None
        )

    else:
        return

    if recipient:

        create_notification(
            recipient=recipient,
            title='New Message',
            message=(
                f'You received a new message from '
                f'{sender.get_full_name() or sender.username}.'
            ),
            notification_type='message',
            target_url=reverse(
                'conversation_detail',
                kwargs={
                    'conversation_id': conversation.conversation_id
                }
            )
        )


@login_required
def conversation_list(request):

    profile = get_user_profile(request.user)

    if profile.role == 'patient' and profile.patient:

        patient = profile.patient

        appointments = Appointment.objects.filter(
            patient=patient
        ).select_related('doctor')

        doctor_ids = appointments.values_list(
            'doctor_id',
            flat=True
        ).distinct()

        available_doctors = Doctor.objects.filter(
            doctor_id__in=doctor_ids
        )

        conversations = Conversation.objects.filter(
            patient=patient
        ).select_related(
            'doctor'
        ).prefetch_related(
            'messages'
        )

        return render(request, 'chat/conversation_list.html', {
            'conversations': conversations,
            'available_doctors': available_doctors,
            'role': 'patient'
        })

    elif profile.role == 'doctor' and profile.doctor:

        conversations = Conversation.objects.filter(
            doctor=profile.doctor
        ).select_related(
            'patient'
        ).prefetch_related(
            'messages'
        )

        return render(request, 'chat/conversation_list.html', {
            'conversations': conversations,
            'role': 'doctor'
        })

    raise PermissionDenied("Invalid user profile.")


@login_required
def start_conversation(request, doctor_id):

    profile = get_user_profile(request.user)

    if profile.role != 'patient' or not profile.patient:
        raise PermissionDenied(
            "Only patients can start conversations."
        )

    doctor = get_object_or_404(
        Doctor,
        doctor_id=doctor_id
    )

    has_appointment = Appointment.objects.filter(
        patient=profile.patient,
        doctor=doctor
    ).exists()

    if not has_appointment:
        raise PermissionDenied(
            "You can only contact doctors you have appointments with."
        )

    conversation, created = Conversation.objects.get_or_create(
        doctor=doctor,
        patient=profile.patient
    )

    return redirect(
        'conversation_detail',
        conversation_id=conversation.conversation_id
    )


@login_required
def conversation_detail(request, conversation_id):

    conversation = get_conversation_for_user(
        request.user,
        conversation_id
    )

    profile = get_user_profile(request.user)

    messages = conversation.messages.select_related(
        'sender'
    ).all()

    messages.filter(
        is_read=False
    ).exclude(
        sender=request.user
    ).update(is_read=True)

    return render(request, 'chat/conversation.html', {
        'conversation': conversation,
        'messages': messages,
        'profile': profile
    })


@login_required
@require_http_methods(["GET", "POST"])
def conversation_messages(request, conversation_id):

    conversation = get_conversation_for_user(
        request.user,
        conversation_id
    )

    if request.method == 'POST':

        content = request.POST.get('content', '').strip()

        if not content:
            return JsonResponse({
                'error': 'Message cannot be empty.'
            }, status=400)

        if len(content) > 5000:
            return JsonResponse({
                'error': 'Message is too long.'
            }, status=400)

        message = Message.objects.create(
            conversation=conversation,
            sender=request.user,
            content=content
        )

        notify_message_recipient(
            conversation,
            request.user
        )

        return JsonResponse({
            'id': message.message_id,
            'content': message.content,
            'sender': request.user.username,
            'sender_id': request.user.id,
            'timestamp': timezone.localtime(
                message.timestamp
            ).strftime('%d/%m/%Y %H:%M'),
            'is_mine': True
        })

    messages = conversation.messages.select_related(
        'sender'
    ).all()

    messages.filter(
        is_read=False
    ).exclude(
        sender=request.user
    ).update(is_read=True)

    data = []

    for message in messages:

        data.append({
            'id': message.message_id,
            'content': message.content,
            'sender': message.sender.username,
            'sender_id': message.sender_id,
            'timestamp': timezone.localtime(
                message.timestamp
            ).strftime('%d/%m/%Y %H:%M'),
            'is_mine': message.sender_id == request.user.id
        })

    return JsonResponse({
        'messages': data
    })
