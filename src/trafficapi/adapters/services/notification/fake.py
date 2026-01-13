from src.trafficapi.domain.ports.services.notification import (
    NotificationServiceInterface,
)
from src.trafficapi.domain.shared.messages import Message


class FakeNotificationService(NotificationServiceInterface):
    async def send_notification(
        self, target, message: Message
    ):
        print("Sending notification to %s" % target)
        print(f"{message.subject}")
        print(f"{message.body}")
        print(message.subject)
