from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('quick-login/', views.quick_login_view, name='quick_login'),
    path('quick-leave/', views.quick_leave_view, name='quick_leave'),
    path('profile/', views.profile_view, name='profile'),
]


