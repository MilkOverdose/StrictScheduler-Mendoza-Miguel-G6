from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Goal, Routine

User = get_user_model()


class Command(BaseCommand):
    help = "Create demo accounts (one per role) and sample goals/routines. Safe to re-run."

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            username='admin_demo',
            defaults={'email': 'admin_demo@example.com', 'role': 'ADMIN',
                      'is_staff': True, 'is_superuser': True},
        )
        admin.set_password('AdminTest123!')
        admin.role, admin.is_staff, admin.is_superuser = 'ADMIN', True, True
        admin.save()

        member, _ = User.objects.get_or_create(
            username='member_demo',
            defaults={'email': 'member_demo@example.com', 'role': 'MEMBER'},
        )
        member.set_password('MemberTest123!')
        member.role = 'MEMBER'
        member.save()

        today = timezone.localdate()
        samples = [
            ('Pass Finals with 90%+', 'ACADEMIC', 30, 'Prepare for end-of-term exams.',
             [('Morning review', time(6, 0), time(7, 0), 'DAILY'),
              ('Practice problems', time(19, 0), time(20, 30), 'WEEKDAYS')]),
            ('Get Fit', 'FITNESS', 60, 'Build a consistent workout habit.',
             [('Gym session', time(17, 0), time(18, 0), 'WEEKDAYS'),
              ('Long run', time(7, 0), time(8, 0), 'WEEKENDS')]),
            ('Learn Django', 'WORK', 45, 'Finish a portfolio project.',
             [('Coding block', time(21, 0), time(22, 0), 'DAILY')]),
        ]
        for title, cat, days, desc, routines in samples:
            goal, created = Goal.objects.get_or_create(
                user=member, title=title,
                defaults={'category': cat, 'description': desc, 'status': 'ACTIVE',
                          'target_date': today + timedelta(days=days)},
            )
            if created:
                for r_title, start, end, freq in routines:
                    Routine.objects.create(user=member, goal=goal, title=r_title,
                                           start_time=start, end_time=end,
                                           frequency=freq, is_active=True)
        self.stdout.write(self.style.SUCCESS(
            'Demo data ready: admin_demo / member_demo'))