from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings


class Command(BaseCommand):
    help = 'Test email sending'

    def handle(self, *args, **options):
        try:
            send_mail(
                subject='Тестовое письмо из Blogicum',
                message='Привет! Это тестовое письмо.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=['test@example.com'],
                fail_silently=False,
            )
            self.stdout.write(
                self.style.SUCCESS(
                    'Письмо отправлено! Проверьте папку sent_emails/')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Ошибка отправки: {e}')
            )
