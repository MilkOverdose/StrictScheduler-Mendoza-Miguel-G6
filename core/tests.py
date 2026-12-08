from datetime import date, time, timedelta
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Goal, Routine, RoutineLog
from datetime import date, time, timedelta
from django.utils import timezone

User = get_user_model()


class StrictSchedulerHardeningTests(TestCase):
    def setUp(self):
        self.member_a = User.objects.create_user(
            username='member_a',
            email='a@example.com',
            password='StrongPassword123!',
            role='MEMBER'
        )
        self.member_b = User.objects.create_user(
            username='member_b',
            email='b@example.com',
            password='StrongPassword123!',
            role='MEMBER'
        )
        self.admin_user = User.objects.create_user(
            username='admin_user',
            email='admin@example.com',
            password='AdminPassword123!',
            role='ADMIN',
            is_staff=True
        )
        self.tomorrow = date.today() + timedelta(days=1)
        self.goal_a = Goal.objects.create(
            user=self.member_a,
            title='Complete Django Hardening',
            description='Finish all PD3 tests',
            category='ACADEMIC',
            target_date=self.tomorrow,
            status='ACTIVE'
        )
        self.routine_a = Routine.objects.create(
            user=self.member_a,
            goal=self.goal_a,
            title='Morning Study Block',
            frequency='DAILY',
            start_time=time(8, 0),
            end_time=time(9, 30),
            is_active=True
        )

    # 1. Login Required Enforcement
    def test_login_required_for_protected_views(self):
        protected_urls = [
            reverse('goal_list'),
            reverse('goal_create'),
            reverse('routine_list'),
            reverse('routine_create'),
            reverse('admin_dashboard'),
        ]
        for url in protected_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn(reverse('login'), response.url)

    # 2. Valid Goal Creation
    def test_create_goal_valid_input(self):
        self.client.login(username='member_a', password='StrongPassword123!')
        response = self.client.post(reverse('goal_create'), {
            'title': 'Read System Design',
            'description': 'One chapter per day',
            'category': 'PERSONAL',
            'target_date': (date.today() + timedelta(days=7)).isoformat(),
            'status': 'ACTIVE',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Goal.objects.filter(user=self.member_a, title='Read System Design').exists())

    # 3. Invalid Goal Creation (Past Target Date)
    def test_create_goal_rejects_past_target_date(self):
        self.client.login(username='member_a', password='StrongPassword123!')
        yesterday = (timezone.localdate() - timedelta(days=1)).isoformat()
        response = self.client.post(reverse('goal_create'), {
            'title': 'Past Goal',
            'description': 'Should fail validation',
            'category': 'ACADEMIC',
            'target_date': yesterday,
            'status': 'ACTIVE',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Goal.objects.filter(title='Past Goal').exists())

    # 4. Valid Routine Creation
    def test_create_routine_valid_input(self):
        self.client.login(username='member_a', password='StrongPassword123!')
        response = self.client.post(reverse('routine_create'), {
            'goal': self.goal_a.pk,
            'title': 'Evening Review',
            'frequency': 'DAILY',
            'start_time': '18:00',
            'end_time': '19:00',
            'notes': 'Review test coverage',
            'is_active': True,
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Routine.objects.filter(user=self.member_a, title='Evening Review').exists())

    # 5. Invalid Routine Creation (End Time Before Start Time)
    def test_create_routine_rejects_invalid_time_range(self):
        self.client.login(username='member_a', password='StrongPassword123!')
        response = self.client.post(reverse('routine_create'), {
            'goal': self.goal_a.pk,
            'title': 'Broken Time Routine',
            'frequency': 'DAILY',
            'start_time': '15:00',
            'end_time': '14:00',
            'is_active': True,
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Routine.objects.filter(title='Broken Time Routine').exists())

    # 6. Business Rule: Overlapping Time-Slot Conflict Detection
    def test_create_routine_rejects_overlapping_time_slot(self):
        self.client.login(username='member_a', password='StrongPassword123!')
        response = self.client.post(reverse('routine_create'), {
            'goal': self.goal_a.pk,
            'title': 'Conflicting Block',
            'frequency': 'DAILY',
            'start_time': '08:30',
            'end_time': '10:00',
            'is_active': True,
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Routine.objects.filter(title='Conflicting Block').exists())

    # 7. Security / IDOR Protection: Block Access to Another User's Goal
    def test_member_cannot_view_edit_or_delete_other_users_goal(self):
        self.client.login(username='member_b', password='StrongPassword123!')
        self.assertEqual(self.client.get(reverse('goal_detail', args=[self.goal_a.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse('goal_update', args=[self.goal_a.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('goal_delete', args=[self.goal_a.pk])).status_code, 404)
        self.assertTrue(Goal.objects.filter(pk=self.goal_a.pk).exists())

    # 8. Security / IDOR Protection: Block Access to Another User's Routine
    def test_member_cannot_edit_or_delete_other_users_routine(self):
        self.client.login(username='member_b', password='StrongPassword123!')
        self.assertEqual(self.client.get(reverse('routine_update', args=[self.routine_a.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('routine_delete', args=[self.routine_a.pk])).status_code, 404)
        self.assertTrue(Routine.objects.filter(pk=self.routine_a.pk).exists())

    # 9. Role-Based Access Control: Member Blocked from Admin Dashboard, Admin Allowed
    def test_role_based_admin_dashboard_access(self):
        self.client.login(username='member_a', password='StrongPassword123!')
        member_resp = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(member_resp.status_code, 302)

        self.client.login(username='admin_user', password='AdminPassword123!')
        admin_resp = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(admin_resp.status_code, 200)
        self.assertContains(admin_resp, 'Complete Django Hardening')

    # 10. POST-Only Daily Check-in Toggle & Goal Progress Calculation
    def test_routine_toggle_complete_post_only_and_progress(self):
        self.client.login(username='member_a', password='StrongPassword123!')
        toggle_url = reverse('routine_toggle_complete', args=[self.routine_a.pk])

        # GET request must be rejected (405 Method Not Allowed)
        self.assertEqual(self.client.get(toggle_url).status_code, 405)

        # POST marks routine completed today -> 100% progress
        resp = self.client.post(toggle_url)
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(RoutineLog.objects.filter(routine=self.routine_a).count(), 1)
        self.assertEqual(self.goal_a.progress_percentage, 100)


class ExtraHardeningTests(TestCase):
    def test_registration_cannot_create_admin(self):
        self.client.post('/register/', {
            'username': 'sneaky', 'email': 's@example.com',
            'password1': 'Str0ngPass!234', 'password2': 'Str0ngPass!234',
            'role': 'ADMIN',
        })
        u = User.objects.get(username='sneaky')
        self.assertEqual(u.role, 'MEMBER')

    def test_unknown_url_renders_custom_404(self):
        response = self.client.get('/does-not-exist/')
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'Return to StrictScheduler', status_code=404)
