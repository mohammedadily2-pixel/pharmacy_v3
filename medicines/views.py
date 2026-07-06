
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import Medicine
from .forms import MedicineForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'medicines/login.html', {})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    today     = timezone.now().date()
    soon_date = today + timedelta(days=30)

    total     = Medicine.objects.count()
    expired   = Medicine.objects.filter(expiry_date__lt=today).count()
    expiring  = Medicine.objects.filter(
                    expiry_date__gte=today,
                    expiry_date__lte=soon_date
                ).count()
    good      = Medicine.objects.filter(expiry_date__gt=soon_date).count()
    recent    = Medicine.objects.order_by('-date_added')[:5]

    return render(request, 'medicines/dashboard.html', {
        'total'  : total,
        'expired': expired,
        'expiring': expiring,
        'good'   : good,
        'recent' : recent,
    })


@login_required
def medicine_list(request):
    query     = request.GET.get('search', '')
    medicines = Medicine.objects.all()
    if query:
        medicines = medicines.filter(name__icontains=query)
    return render(request, 'medicines/medicine_list.html', {
        'medicines': medicines,
        'query'    : query,
    })


@login_required
def add_medicine(request):
    if request.method == 'POST':
        form = MedicineForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Medicine added successfully!')
            return redirect('medicine_list')
        else:
            messages.error(request, 'Error! Please check the form.')
    else:
        form = MedicineForm()
    return render(request, 'medicines/add_medicine.html', {'form': form})


@login_required
def edit_medicine(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    if request.method == 'POST':
        form = MedicineForm(request.POST, instance=medicine)
        if form.is_valid():
            form.save()
            messages.success(request, 'Medicine updated successfully!')
            return redirect('medicine_list')
    else:
        form = MedicineForm(instance=medicine)
    return render(request, 'medicines/add_medicine.html', {
        'form'    : form,
        'editing' : True,
        'medicine': medicine,
    })


@login_required
def delete_medicine(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    medicine.delete()
    messages.success(request, 'Medicine deleted.')
    return redirect('medicine_list')


@login_required
def expired_medicines(request):
    today     = timezone.now().date()
    medicines = Medicine.objects.filter(expiry_date__lt=today)
    return render(request, 'medicines/expired.html', {'medicines': medicines})


@login_required
def expiring_soon(request):
    today     = timezone.now().date()
    soon_date = today + timedelta(days=30)
    medicines = Medicine.objects.filter(
        expiry_date__gte=today,
        expiry_date__lte=soon_date
    )
    return render(request, 'medicines/expiring_soon.html', {'medicines': medicines})
# Create your views here.
