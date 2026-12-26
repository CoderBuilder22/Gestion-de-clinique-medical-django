import json
import requests

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from core.models import UserProfile
from medical_records.models import (
    MedicalRecord,
    Prescription,
    MedicalAnalysis
)

from .models import ChatSession, ChatMessage


def get_current_patient(request):

    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        return None

    if profile.role != 'patient' or not profile.patient:
        return None

    return profile.patient


def get_patient_context(patient):

    records = MedicalRecord.objects.filter(
        patient=patient
    ).order_by('-created_at')[:5]

    context = f"""
    Patient age: {patient.age}

    Medical history:
    {patient.medical_history}

    Medical records:
    """

    for record in records:

        context += f"""
        Date: {record.created_at}
        Doctor: {record.doctor}
        Observations: {record.observations}
        Treatment: {record.treatment}
        """

        prescriptions = Prescription.objects.filter(
            medical_record=record
        )

        for prescription in prescriptions:

            context += f"""
            Medication: {prescription.medication_name}
            Dosage: {prescription.dosage}
            Duration: {prescription.duration}
            Instructions: {prescription.instructions}
            Prescribed at: {prescription.prescribed_at}
            """

    analyses = MedicalAnalysis.objects.filter(
        patient=patient
    ).order_by('-analysis_date')[:10]

    context += "\nMedical analyses:\n"

    for analysis in analyses:

        context += f"""
        Type: {analysis.analysis_type}
        Result: {analysis.result}
        Date: {analysis.analysis_date}
        """

    return context


@login_required
def chat_page(request):

    patient = get_current_patient(request)

    if not patient:
        return render(
            request,
            'appointments/access_denied.html'
        )

    sessions = ChatSession.objects.filter(
        patient=patient
    ).order_by('-created_at')

    return render(
        request,
        'chatbot/chat.html',
        {'sessions': sessions}
    )


@login_required
@require_POST
def send_message(request):

    patient = get_current_patient(request)

    if not patient:
        return JsonResponse(
            {'error': 'Access denied.'},
            status=403
        )

    try:
        data = json.loads(request.body)

        message = data.get('message', '').strip()
        session_id = data.get('session_id')

        if not message:
            return JsonResponse(
                {'error': 'Message cannot be empty.'},
                status=400
            )

        if len(message) > 4000:
            return JsonResponse(
                {'error': 'Message is too long.'},
                status=400
            )

        if session_id:
            session = get_object_or_404(
                ChatSession,
                id=session_id,
                patient=patient
            )
        else:
            session = ChatSession.objects.create(
                patient=patient,
                title=message[:60]
            )

        previous_messages = list(
            session.messages.order_by('-created_at')[:10]
        )

        previous_messages.reverse()

        ChatMessage.objects.create(
            session=session,
            sender='patient',
            message=message
        )

        patient_context = get_patient_context(patient)

        messages = [
            {
                "role": "system",
                "content": f"""
                You are a helpful medical assistant in a clinic
                management application.

                Answer the patient using the medical information
                provided below when the question concerns their
                personal health.

                PATIENT MEDICAL INFORMATION:
                {patient_context}

                RULES:
                - Answer clearly and simply.
                - Never invent patient information.
                - If information is missing, say so.
                - Do not diagnose diseases.
                - Do not prescribe medications.
                - Do not change medication dosages.
                - Explain medical terminology when asked.
                - For medical decisions, recommend contacting
                  the patient's doctor.
                - For emergency symptoms, advise immediate
                  medical attention.
                - Do not reveal another patient's information.
                """
            }
        ]

        for old_message in previous_messages:

            messages.append({
                "role": (
                    "user" if old_message.sender == 'patient'
                    else "assistant"
                ),
                "content": old_message.message
            })

        messages.append({
            "role": "user",
            "content": message
        })

        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "phi3:mini",
                "messages": messages,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        answer = response.json()['message']['content']

        ChatMessage.objects.create(
            session=session,
            sender='bot',
            message=answer
        )

        return JsonResponse({
            'answer': answer,
            'session_id': session.id
        })

    except requests.RequestException:
        return JsonResponse(
            {'error': 'The AI service is unavailable. Please try again.'},
            status=503
        )

    except (json.JSONDecodeError, ValueError):
        return JsonResponse(
            {'error': 'Invalid request.'},
            status=400
        )