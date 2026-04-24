from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from adr_app.models import UserProfile

class Command(BaseCommand):
    help = 'Create sample users with different roles'

    def handle(self, *args, **kwargs):
        # Create patient user
        if not User.objects.filter(username='patient').exists():
            user = User.objects.create_user(
                username='patient',
                email='patient@example.com',
                password='password123',
                first_name='John',
                last_name='Doe'
            )
            UserProfile.objects.create(
                user=user,
                role='patient',
                age=30,
                gender='male',
                primary_diagnosis='Hypertension',
                allergies='Penicillin'
            )
            self.stdout.write(self.style.SUCCESS('Created patient user: patient/password123'))

        # Create doctor user
        if not User.objects.filter(username='doctor').exists():
            user = User.objects.create_user(
                username='doctor',
                email='doctor@example.com',
                password='password123',
                first_name='Dr. Sarah',
                last_name='Smith'
            )
            UserProfile.objects.create(
                user=user,
                role='doctor',
                age=45,
                gender='female',
                specialization='Cardiology',
                institution='City Hospital'
            )
            self.stdout.write(self.style.SUCCESS('Created doctor user: doctor/password123'))

        # Create pharmacist user
        if not User.objects.filter(username='pharmacist').exists():
            user = User.objects.create_user(
                username='pharmacist',
                email='pharmacist@example.com',
                password='password123',
                first_name='Mike',
                last_name='Johnson'
            )
            UserProfile.objects.create(
                user=user,
                role='pharmacist',
                age=38,
                gender='male',
                specialization='Clinical Pharmacy',
                institution='City Pharmacy'
            )
            self.stdout.write(self.style.SUCCESS('Created pharmacist user: pharmacist/password123'))

        # Create admin user
        if not User.objects.filter(username='admin').exists():
            user = User.objects.create_user(
                username='admin',
                email='admin@example.com',
                password='password123',
                first_name='Admin',
                last_name='User',
                is_staff=True,
                is_superuser=True
            )
            UserProfile.objects.create(
                user=user,
                role='admin'
            )
            self.stdout.write(self.style.SUCCESS('Created admin user: admin/password123'))

        self.stdout.write(self.style.SUCCESS('Sample users created successfully!'))