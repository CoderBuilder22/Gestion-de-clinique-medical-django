from django.contrib import admin
from .models import Conversation, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ('timestamp',)


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = (
        'conversation_id',
        'doctor',
        'patient',
        'created_at'
    )
    list_filter = ('created_at',)
    search_fields = (
        'doctor__name',
        'patient__first_name',
        'patient__last_name'
    )
    inlines = [MessageInline]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = (
        'message_id',
        'conversation',
        'sender',
        'timestamp',
        'is_read'
    )
    list_filter = ('is_read', 'timestamp')
    search_fields = ('content', 'sender__username')
    readonly_fields = ('timestamp',)
