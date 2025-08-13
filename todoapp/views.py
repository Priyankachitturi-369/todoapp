from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, authenticate
from datetime import datetime, timedelta
from .models import Task

# ✅ SINGLE COMBINED home() view — supports add, search, filter
@login_required
def home(request):
    # Handle task creation
    if request.method == "POST":
        task_content = request.POST.get("task")
        task_priority = request.POST.get("priority")
        task_category = request.POST.get("category")
        if task_content:
            Task.objects.create(
                content=task_content,
                priority=task_priority,
                category=task_category,
                user=request.user
            )
        return redirect("home")

    # Handle search + date filter
    query = request.GET.get("search", "")
    date_filter = request.GET.get("date_filter", "")
    status_filter = request.GET.get("status_filter", "")

    tasks = Task.objects.filter(user=request.user)

    if query:
        tasks = tasks.filter(content__icontains=query)

    if date_filter == 'today':
        today = datetime.now().date()
        tasks = tasks.filter(created_at__date=today)
    elif date_filter == 'week':
        start_week = datetime.now().date() - timedelta(days=7)
        tasks = tasks.filter(created_at__date__gte=start_week)
    elif date_filter == 'older':
        week_ago = datetime.now().date() - timedelta(days=7)
        tasks = tasks.filter(created_at__date__lt=week_ago)

    if status_filter == 'completed':  # ✅ STEP 2
        tasks = tasks.filter(is_completed=True)
    elif status_filter == 'incomplete':
        tasks = tasks.filter(is_completed=False)

    return render(request, 'home.html', {'tasks': tasks})

    return render(request, 'home.html', {'tasks': tasks})

# ✅ Delete Task
@login_required
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()
    return redirect("home")

# ✅ Toggle Complete
@login_required
def toggle_complete(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.is_completed = not task.is_completed
    task.save()
    return redirect("home")

# ✅ Login
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

# ✅ Register
def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

@login_required
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)

    if request.method == "POST":
        task.content = request.POST.get("task")
        task.priority = request.POST.get("priority")
        task.category = request.POST.get("category")
        task.save()
        return redirect("home")

    return render(request, "edit_task.html", {"task": task})




# Create your views here.
