from .models import Notification

def create_notification(
    recipient,
    title,
    message,
    notification_type,
    target_url=''
):
    if recipient is None:
        return None

    return Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        notification_type=notification_type,
        target_url=target_url
    )
