from django.test import TestCase, Client
from django.urls import reverse
from datetime import date
from decimal import Decimal
from apps.accounts.models import User
from apps.teachers.models import Teacher, SalaryPayment, StaffLeave


class TeachersModuleTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='admin_t', password='password123', role=User.Role.ADMIN)
        self.user = User.objects.create_user(username='t_bilal', password='password123', role=User.Role.TEACHER)
        self.teacher = Teacher.objects.create(
            user=self.user,
            employee_id='EMP-TEST-01',
            designation=Teacher.Designation.SUBJECT_SPECIALIST,
            qualification='M.Sc',
            joining_date=date(2025, 1, 1),
            basic_salary=Decimal('50000.00'),
            phone_number='+92 300 1122334',
            residential_address='Test Address'
        )

    def test_teacher_list_authenticated(self):
        self.client.login(username='admin_t', password='password123')
        response = self.client.get(reverse('teachers:teacher_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'EMP-TEST-01')

    def test_teacher_detail_view(self):
        self.client.login(username='admin_t', password='password123')
        response = self.client.get(reverse('teachers:teacher_detail', args=[self.teacher.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'EMP-TEST-01')

    def test_salary_calculation(self):
        sal = SalaryPayment.objects.create(
            teacher=self.teacher,
            salary_month='April 2026',
            basic_salary=Decimal('50000.00'),
            allowances=Decimal('5000.00'),
            deductions=Decimal('2000.00')
        )
        self.assertEqual(sal.net_salary, Decimal('53000.00'))


class StaffLeaveHierarchyTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.director = User.objects.create_user(
            username='dir_leave', password='password123', role=User.Role.ADMIN,
            first_name='Director', last_name='User', is_superuser=True, is_staff=True
        )
        self.principal = User.objects.create_user(
            username='prin_leave', password='password123', role=User.Role.PRINCIPAL,
            first_name='Principal', last_name='User', is_staff=True
        )
        self.teacher_user = User.objects.create_user(
            username='tch_leave', password='password123', role=User.Role.TEACHER,
            first_name='Teacher', last_name='Ali'
        )
        self.teacher_profile = Teacher.objects.create(
            user=self.teacher_user,
            employee_id='EMP-TCH-901',
            designation=Teacher.Designation.SUBJECT_SPECIALIST,
            qualification='M.Sc',
            joining_date=date(2025, 1, 1),
            basic_salary=Decimal('45000.00'),
            phone_number='03001112233',
            residential_address='Lahore'
        )
        self.principal_profile = Teacher.objects.create(
            user=self.principal,
            employee_id='EMP-PRN-901',
            staff_type=Teacher.StaffType.NON_TEACHING,
            designation=Teacher.Designation.ADMIN_OFFICER,
            qualification='Ph.D',
            joining_date=date(2024, 1, 1),
            basic_salary=Decimal('90000.00'),
            phone_number='03009998877',
            residential_address='Lahore'
        )

    def test_teacher_leave_approved_only_by_principal_director_view_only(self):
        # 1. Teacher submits leave
        self.client.force_login(self.teacher_user)
        resp = self.client.post(reverse('teachers:leave_initiate'), {
            'leave_type': StaffLeave.LeaveType.CASUAL,
            'start_date': '2026-12-01',
            'end_date': '2026-12-02',
            'reason': 'Family event',
        })
        self.assertEqual(resp.status_code, 302)
        leave = StaffLeave.objects.get(teacher=self.teacher_profile)
        self.assertEqual(leave.status, StaffLeave.Status.PENDING)

        # 2. Director can VIEW teacher leave in both leave_list and leave_applications, without approve/reject buttons
        self.client.force_login(self.director)
        list_resp = self.client.get(reverse('teachers:leave_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, 'Family event')

        apps_resp = self.client.get(reverse('teachers:leave_applications'))
        self.assertEqual(apps_resp.status_code, 200)
        self.assertContains(apps_resp, 'Family event')
        self.assertNotContains(apps_resp, f'id="approve-btn-{leave.pk}"')

        # 3. Director attempting to approve/reject teacher leave is BLOCKED
        act_resp = self.client.post(reverse('teachers:leave_action', args=[leave.pk]), {'action': 'APPROVE'})
        self.assertEqual(act_resp.status_code, 302)
        leave.refresh_from_db()
        self.assertEqual(leave.status, StaffLeave.Status.PENDING)
        self.assertIsNone(leave.approved_by)

        # 4. Principal views teacher leave WITH approve button and approves it
        self.client.force_login(self.principal)
        p_apps = self.client.get(reverse('teachers:leave_applications'))
        self.assertEqual(p_apps.status_code, 200)
        self.assertContains(p_apps, f'id="approve-btn-{leave.pk}"')

        p_act = self.client.post(reverse('teachers:leave_action', args=[leave.pk]), {'action': 'APPROVE'})
        self.assertEqual(p_act.status_code, 302)
        leave.refresh_from_db()
        self.assertEqual(leave.status, StaffLeave.Status.APPROVED)
        self.assertEqual(leave.approved_by, self.principal)

    def test_principal_leave_approved_only_by_director(self):
        # 1. Principal submits leave
        self.client.force_login(self.principal)
        resp = self.client.post(reverse('teachers:leave_initiate'), {
            'leave_type': StaffLeave.LeaveType.MEDICAL,
            'start_date': '2026-12-05',
            'end_date': '2026-12-06',
            'reason': 'Medical checkup',
        })
        self.assertEqual(resp.status_code, 302)
        leave = StaffLeave.objects.get(teacher=self.principal_profile)
        self.assertEqual(leave.status, StaffLeave.Status.PENDING)

        # 2. Principal can view their own leave in leave_list and leave_applications, but CANNOT approve it
        p_list = self.client.get(reverse('teachers:leave_list'))
        self.assertContains(p_list, 'Medical checkup')
        p_apps = self.client.get(reverse('teachers:leave_applications'))
        self.assertContains(p_apps, 'Medical checkup')
        self.assertNotContains(p_apps, f'id="approve-btn-{leave.pk}"')

        self.client.post(reverse('teachers:leave_action', args=[leave.pk]), {'action': 'APPROVE'})
        leave.refresh_from_db()
        self.assertEqual(leave.status, StaffLeave.Status.PENDING)

        # 3. Director sees Principal's leave WITH approve button and approves it
        self.client.force_login(self.director)
        d_apps = self.client.get(reverse('teachers:leave_applications'))
        self.assertContains(d_apps, f'id="approve-btn-{leave.pk}"')
        self.client.post(reverse('teachers:leave_action', args=[leave.pk]), {'action': 'APPROVE'})
        leave.refresh_from_db()
        self.assertEqual(leave.status, StaffLeave.Status.APPROVED)
        self.assertEqual(leave.approved_by, self.director)
