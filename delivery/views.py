from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponse
from django.utils import timezone
from datetime import date

from .models import Job, User, SavedJob, AppliedJob
from django.db.models import Q
from django.contrib import messages

def index(request):
    return render(request, 'delivery/index.html')


def open_signup(request):
    return render(request, 'delivery/signup.html')


def signup(request):
    if request.method == 'POST':
        values = {
            'username': request.POST.get('username'),
            'password': request.POST.get('password'),
            'email': request.POST.get('email'),
            'phone': request.POST.get('phone'),
            'address': request.POST.get('address'),
        }
        if not all(values.values()):
            return HttpResponse("All fields are required.", status=400)
        if User.objects.filter(username=values['username']).exists():
            return HttpResponse("Duplicate Username!", status=409)
        User.objects.create(**values)
        return redirect('open_signin')
    return redirect('open_signup')


def open_signin(request):
    return render(request, 'delivery/signin.html')


def signin(request):
    
    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            customer = User.objects.get(
                username=username,
                password=password
            )

            # Create session
            request.session['username'] = customer.username

            # Admin login
            if customer.username.lower() == 'admin':
                return redirect('admin_home')

            # Normal user login
            return redirect('jobseeker_home')

        except User.DoesNotExist:

            messages.error(request, 'Invalid username or password.')

            return redirect('open_signin')

    return redirect('open_signin')

def signout(request):
    request.session.flush()
    return redirect('open_signin')


def open_add_job(request):
    return render(request, 'delivery/add_job.html')


def add_job(request):
    if request.method != 'POST':
        return redirect('open_add_job')

    values = {
        'job_title': request.POST.get('job_title'),
        'company_name': request.POST.get('company_name'),
        'job_description': request.POST.get('job_description'),
        'job_role': request.POST.get('job_role'),
        'required_skills': request.POST.get('required_skills'),
        'experienced_required': request.POST.get('experienced_required'),
        'job_location': request.POST.get('job_location'),
        'employement_type': request.POST.get('employement_type'),
        'salary': request.POST.get('salary'),
        'application_deadline': request.POST.get('application_deadline'),
        'apply_link': request.POST.get('apply_link'),
        'company_logo': request.POST.get('company_logo'),
        'job_status': request.POST.get('job_status', 'ACTIVE'),
    }
    required_fields = [
        'job_title', 'company_name', 'job_description', 'job_role',
        'required_skills', 'experienced_required', 'job_location',
        'employement_type', 'salary', 'application_deadline',
    ]
    if not all(values[field] for field in required_fields):
        return HttpResponse("All required fields must be filled.", status=400)
    try:
        date.fromisoformat(values['application_deadline'])
    except (TypeError, ValueError):
        return HttpResponse("Application deadline must be a valid date.", status=400)

    try:
        values['no_of_openings'] = int(request.POST.get('no_of_openings'))
    except (TypeError, ValueError):
        return HttpResponse("Number of openings must be a positive integer.", status=400)
    if values['no_of_openings'] < 1:
        return HttpResponse("Number of openings must be a positive integer.", status=400)

    if Job.objects.filter(job_title=values['job_title'], company_name=values['company_name']).exists():
        return HttpResponse("This job notification already exists.", status=409)

    Job.objects.create(**values)
    return redirect('show_job')


def admin_home(request):
    return render(request, 'delivery/admin_home.html')


def show_job(request):
    jobs = Job.objects.all().order_by('-id')
    return render(request, 'delivery/show_job.html', {'job': jobs})


def open_update_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    return render(request, 'delivery/update_job.html', {'job': job})


def update_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method != 'POST':
        return redirect('open_update_job', job_id=job_id)

    try:
        no_of_openings = int(request.POST.get('no_of_openings'))
    except (TypeError, ValueError):
        return HttpResponse("Number of openings must be a positive integer.", status=400)
    if no_of_openings < 1:
        return HttpResponse("Number of openings must be a positive integer.", status=400)

    posted_values = {
        'job_title': request.POST.get('job_title'),
        'company_name': request.POST.get('company_name'),
        'job_description': request.POST.get('job_description'),
        'job_role': request.POST.get('job_role'),
        'required_skills': request.POST.get('required_skills'),
        'experienced_required': request.POST.get('experienced_required'),
        'job_location': request.POST.get('job_location'),
        'employement_type': request.POST.get('employement_type'),
        'salary': request.POST.get('salary'),
        'application_deadline': request.POST.get('application_deadline'),
        'apply_link': request.POST.get('apply_link'),
        'company_logo': request.POST.get('company_logo'),
        'job_status': request.POST.get('job_status', job.job_status),
        'no_of_openings': no_of_openings,
    }
    required_fields = [
        'job_title', 'company_name', 'job_description', 'job_role',
        'required_skills', 'experienced_required', 'job_location',
        'employement_type', 'salary', 'application_deadline',
    ]
    if not all(posted_values[field] for field in required_fields):
        return HttpResponse("All required fields must be filled.", status=400)
    try:
        date.fromisoformat(posted_values['application_deadline'])
    except (TypeError, ValueError):
        return HttpResponse("Application deadline must be a valid date.", status=400)

    for field, value in posted_values.items():
        setattr(job, field, value)
    job.save()
    return redirect('show_job')


def delete_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        job.delete()
    return redirect('show_job')


def manage_job(request, job_id):
    selected_job = get_object_or_404(Job, id=job_id)
    all_jobs = Job.objects.filter(company_name=selected_job.company_name).order_by('-id')

    search = request.GET.get('search', '')
    location = request.GET.get('location', '')
    employment = request.GET.get('employment', '')
    experience = request.GET.get('experience', '')
    status = request.GET.get('status', '')

    if search:
        all_jobs = all_jobs.filter(job_title__icontains=search)
    if location:
        all_jobs = all_jobs.filter(job_location__icontains=location)
    if employment:
        all_jobs = all_jobs.filter(employement_type=employment)
    if experience:
        all_jobs = all_jobs.filter(experienced_required__icontains=experience)
    if status:
        all_jobs = all_jobs.filter(job_status=status)

    company_all_jobs = Job.objects.filter(company_name=selected_job.company_name)
    today = timezone.localdate()
    expiring_jobs = []
    for current_job in company_all_jobs:
        if current_job.application_deadline:
            days_left = (current_job.application_deadline - today).days
            if 0 <= days_left <= 3 and current_job.job_status == 'ACTIVE':
                expiring_jobs.append({'job': current_job, 'days_left': days_left})

    context = {
        'company_name': selected_job.company_name,
        'jobs': all_jobs,
        'total_jobs': company_all_jobs.count(),
        'active_jobs': company_all_jobs.filter(job_status='ACTIVE').count(),
        'inactive_jobs': company_all_jobs.filter(job_status='INACTIVE').count(),
        'expiring_jobs': expiring_jobs,
        'search': search,
        'location': location,
        'employment': employment,
        'experience': experience,
        'status': status,
    }
    return render(request, 'delivery/manage_job.html', context)
def jobseeker_home(request):

    username = request.session.get('username')

    if not username:
        return redirect('open_signin')

    # Get active jobs
    job = Job.objects.filter(job_status='ACTIVE')

    # Search filters
    q = request.GET.get('q', '')
    location = request.GET.get('location', '')
    skills = request.GET.get('skills', '')
    experience = request.GET.get('experience', '')
    employeement_type = request.GET.get('employeement_type', '')

    if q:
        job = job.filter(
            Q(job_title__icontains=q) |
            Q(company_name__icontains=q)
        )

    if location:
        job = job.filter(job_location__icontains=location)

    if skills:
        job = job.filter(required_skills__icontains=skills)

    if experience:
        job = job.filter(
            experienced_required__icontains=experience
        )

    if employeement_type:
        job = job.filter(
            employement_type=employeement_type
        )

    context = {
        'job': job,
        'username': username,
        'q': q,
        'location': location,
        'skills': skills,
        'experience': experience,
        'employeement_type': employeement_type,
    }

    return render(
        request,
        'delivery/jobseeker_home.html',
        context
    )
def job_detail(request, job_id):

    username = request.session.get('username')

    if not username:
        return redirect('open_signin')

    job = get_object_or_404(
        Job,
        id=job_id
    )

    context = {
        'job': job,
        'username': username
    }

    return render(
        request,
        'delivery/job_detail.html',
        context
    )
    
def save_job(request, job_id):

    if request.method == 'POST':

        username = request.session.get('username')

        if not username:
            return redirect('open_signin')

        customer = get_object_or_404(
            User,
            username=username
        )

        job = get_object_or_404(Job, id=job_id)

        saved_job, created = SavedJob.objects.get_or_create(
            customer=customer,
            job=job
        )

        if created:
            messages.success(
                request,
                'Job saved successfully!'
            )
        else:
            messages.info(
                request,
                'You have already saved this job!'
            )

        return redirect('saved_jobs')

    return redirect('jobseeker_home')

def saved_jobs(request):

    username = request.session.get('username')

    if not username:
        return redirect('open_signin')

    customer = get_object_or_404(
        User,
        username=username
    )

    saved_job_list = SavedJob.objects.filter(
        customer=customer
    ).select_related('job').order_by('-saved_at')

    return render(
        request,
        'delivery/saved_job.html',
        {
            'username': username,
            'saved_job_list': saved_job_list
        }
    )

def remove_saved_job(request, saved_id):
    username = request.session.get('username')
    customer = get_object_or_404(User, username=username)
    saved_job = get_object_or_404(SavedJob,id=saved_id,customer=customer)
    saved_job.delete()
    return redirect('delivery/saved_jobs')

def apply_job(request, job_id):
    username = request.session.get('username')
    if not username:
        return redirect('delivery/open_signin')
    customer = get_object_or_404(User,username=username)
    job = get_object_or_404(Job, id=job_id)
    # Check whether already applied
    already_applied = AppliedJob.objects.filter(customer=customer,job=job).exists()
    if already_applied:
        messages.warning(request,'You have already applied for this job.')
        return redirect('delivery/applied_jobs')
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        qualification = request.POST.get('qualification')
        experience = request.POST.get('experience')
        cover_letter = request.POST.get('cover_letter')
        if not all([full_name,email,mobile,qualification]):
            messages.error(request,'Please fill all required fields.')
        else:
            AppliedJob.objects.create(customer=customer,job=job,full_name=full_name,email=email,mobile=mobile,qualification=qualification,experience=experience,cover_letter=cover_letter)
            messages.success(request,'Your job application was submitted successfully!')
            return redirect('delivery/applied_jobs')
    return render(request,'delivery/apply_job.html',{'job': job,'username': username,'customer': customer})

def applied_jobs(request):
    username = request.session.get('username')
    if not username:
        return redirect('delivery/open_signin')
    customer = get_object_or_404(User,username=username)
    applied_job_list = AppliedJob.objects.filter(customer=customer).select_related('job').order_by('-applied_at')
    return render(request,'delivery/myapplications.html',{'username': username,'applications': applied_job_list})

def myapplications(request):
    username = request.session.get('username')

    if not username:
        return redirect('delivery/open_signin')

    customer = User.objects.get(username=username)

    applications = AppliedJob.objects.filter(
        customer=customer
    ).select_related('job').order_by('-applied_at')

    return render(request, 'delivery/myapplications.html', {
        'applications': applications
    })