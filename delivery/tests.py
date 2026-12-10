from django.test import TestCase
from django.urls import reverse

from .models import Job, User


class JobFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create(
            username='admin',
            password='password',
            email='admin@example.com',
            phone='1234567890',
            address='Test address',
        )

    def job_data(self, **overrides):
        data = {
            'job_title': 'Django Developer',
            'company_name': 'Example Corp',
            'job_description': 'Build and maintain web applications.',
            'job_role': 'Backend Developer',
            'required_skills': 'Python, Django',
            'experienced_required': '2+ years',
            'job_location': 'Remote',
            'employement_type': 'FULL-TIME',
            'salary': '50000',
            'no_of_openings': '3',
            'application_deadline': '2026-12-31',
            'apply_link': 'https://example.com/jobs/1',
            'company_logo': '',
            'job_status': 'ACTIVE',
        }
        data.update(overrides)
        return data

    def test_signin_and_signout(self):
        response = self.client.post(reverse('signin'), {
            'username': 'admin',
            'password': 'password',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.session['user_id'], self.user.id)

        response = self.client.get(reverse('signout'))
        self.assertRedirects(response, reverse('open_signin'))
        self.assertNotIn('user_id', self.client.session)

    def test_add_job_uses_model_field_names(self):
        response = self.client.post(reverse('add_job'), self.job_data())
        self.assertRedirects(response, reverse('show_job'))
        job = Job.objects.get()
        self.assertEqual(job.no_of_openings, 3)
        self.assertEqual(job.employement_type, 'FULL-TIME')

    def test_update_job_saves_changes(self):
        job = Job.objects.create(
            job_title='Old title',
            company_name='Example Corp',
            job_description='Old description',
            job_role='Old role',
            required_skills='Old skill',
            experienced_required='1 year',
            job_location='Delhi',
            employement_type='FULL-TIME',
            salary='30000',
            no_of_openings=1,
            application_deadline='2026-12-31',
            apply_link='',
            company_logo='',
            job_status='ACTIVE',
        )
        response = self.client.post(
            reverse('update_job', args=[job.id]),
            self.job_data(job_title='Updated title'),
        )
        self.assertRedirects(response, reverse('show_job'))
        job.refresh_from_db()
        self.assertEqual(job.job_title, 'Updated title')

    def test_manage_job_route_renders(self):
        job = Job.objects.create(
            job_title='Django Developer',
            company_name='Example Corp',
            job_description='Description',
            job_role='Developer',
            required_skills='Python',
            experienced_required='1 year',
            job_location='Remote',
            employement_type='FULL-TIME',
            salary='40000',
            no_of_openings=2,
            application_deadline='2026-12-31',
            apply_link='',
            company_logo='',
            job_status='ACTIVE',
        )
        response = self.client.get(reverse('manage_job', args=[job.id]))
        self.assertEqual(response.status_code, 200)
