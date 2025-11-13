
from django.urls import path,include
from todoapp.views import home, register_view, login_view, logout_view, delete_task, task_details, toggle_task

urlpatterns = [
    path('', home, name='home'),
    path('register/', register_view, name='register'),
     path('login/', login_view, name='login'),
    path('task/<int:id>/', task_details, name='task_details'),
    path('task/<int:id>/toggle/', toggle_task, name='toggle_task'),
    path('task/<int:id>/delete/', delete_task, name='delete_task'),
    path('logout/', logout_view, name='logout'),
]