from django.urls import path
from . import views

app_name = 'teachers'

urlpatterns = [
    path('', views.teacher_list_view, name='teacher_list'),
    path('add/', views.teacher_create_view, name='teacher_add'),
    path('<int:pk>/', views.teacher_detail_view, name='teacher_detail'),
    path('<int:pk>/edit/', views.teacher_update_view, name='teacher_edit'),
    path('salaries/', views.salary_list_view, name='salary_list'),

    # Teacher Performance & Appraisal
    path('performance/', views.performance_dashboard_view, name='performance_dashboard'),
    path('performance/evaluate/', views.performance_create_view, name='performance_add'),
    path('performance/<int:pk>/', views.performance_detail_view, name='performance_detail'),

    # ── Leave Management Module ──────────────────────────────────────
    path('leave/initiate/', views.leave_initiate_view, name='leave_initiate'),
    path('leave/list/', views.leave_list_view, name='leave_list'),
    path('leave/balance/', views.leave_balance_view, name='leave_balance'),
    path('leave/applications/', views.leave_applications_view, name='leave_applications'),
    path('leave/<int:pk>/action/', views.leave_action_view, name='leave_action'),
]


