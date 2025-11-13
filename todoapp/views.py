from django.shortcuts import render,redirect, get_object_or_404
from .forms import RegisterForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import LoginForm, TaskForm, RegisterForm
from .models import Task
from django.http import HttpResponseRedirect
from django.urls import reverse

# Create your views here.
@login_required
def home(request):
     # Get all tasks for the current user
    tasks = Task.objects.filter(user=request.user)
    
    # Handle task filtering
    filter_type = request.GET.get('filter', 'all')
    if filter_type == 'pending':
        tasks = tasks.filter(completed=False)
    elif filter_type == 'completed':
        tasks = tasks.filter(completed=True)

    # Handle task creation
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task added successfully!')
            return redirect('home')
    else:
        form = TaskForm()
    
    return render(request, 'todoapp/home.html', {
        'tasks': tasks,
        'form': form,
        'current_filter': filter_type
    })




@login_required
def task_details(request, id):
    # Show detailed view of a specific task
    try:
        task = get_object_or_404(Task, id=id, user=request.user)
        return render(request, 'todoapp/task_details.html', {'task': task})

    except Task.DoesNotExist:
        messages.error(request, 'Task not found or you do not have permission to view it.')
        return redirect('home')
    except Exception as e:
        messages.error(request, f'Error loading task: {str(e)}')
        return redirect('home')

@login_required
def toggle_task(request, id):
    task = get_object_or_404(Task, id=id, user=request.user)
    task.completed = not task.completed
    task.save()
    messages.success(request, f'Task marked as {"completed" if task.completed else "pending"}')
    return redirect('home')


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login') 
    else:
        form = RegisterForm()
    return render(request, 'todoapp/register.html', {'form': form})   



def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('home')
            else:
                messages.error(request, 'Invalid username or password')
    else:
        form = LoginForm()
    return render(request, 'todoapp/login.html', {'form': form})




@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully')
    return redirect('login')


@login_required
def delete_task(request, id):
    try:
        task = get_object_or_404(Task, id=id, user=request.user)
        task_title = task.title
        task.delete()
        
        messages.success(request, f'Task "{task_title}" deleted successfully!')
        
    except Task.DoesNotExist:
        messages.error(request, 'Task not found or you do not have permission to delete it.')
    except Exception as e:
        messages.error(request, f'Error deleting task: {str(e)}')
    
    # Redirect back to the page they came from or home
    next_page = request.META.get('HTTP_REFERER', reverse('home'))
    return HttpResponseRedirect(next_page)
