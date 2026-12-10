from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from apps.accounts.models import User
from apps.accounts.decorators import principal_required, coordinator_required
from apps.core.models import ActivityLog
from .models import Teacher, SalaryPayment, StaffLeave, TeacherPerformance
from .forms import TeacherForm, SalaryPaymentForm, StaffLeaveForm


@login_required
@coordinator_required
def teacher_list_view(request):
    all_qs = Teacher.objects.select_related('user').all()
    
    total_count = all_qs.count()
    teaching_count = all_qs.filter(staff_type=Teacher.StaffType.TEACHING).count()
    non_teaching_count = all_qs.filter(staff_type=Teacher.StaffType.NON_TEACHING).count()

    teachers = all_qs
    
    staff_type = request.GET.get('staff_type', '').strip()
    if staff_type in [Teacher.StaffType.TEACHING, Teacher.StaffType.NON_TEACHING]:
        teachers = teachers.filter(staff_type=staff_type)

    search = request.GET.get('search', '').strip()
    if search:
        teachers = teachers.filter(
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search) |
            Q(employee_id__icontains=search) |
            Q(department__icontains=search) |
            Q(designation__icontains=search) |
            Q(phone_number__icontains=search)
        )

    dept = request.GET.get('department')
    if dept:
        teachers = teachers.filter(department=dept)

    status = request.GET.get('status')
    if status:
        teachers = teachers.filter(status=status)

    return render(request, 'teachers/teacher_list.html', {
        'teachers': teachers,
        'search_query': search,
        'selected_status': status,
        'selected_staff_type': staff_type,
        'total_count': total_count,
        'teaching_count': teaching_count,
        'non_teaching_count': non_teaching_count,
        'page_title': 'Faculty & Staff Directory'
    })


@login_required
@principal_required
def teacher_create_view(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST, request.FILES)
        if form.is_valid():
            # Create user account
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            first_name = form.cleaned_data['first_name']
            last_name = form.cleaned_data['last_name']
            
            # Ensure unique user account for this profile
            base_username = username
            counter = 1
            while User.objects.filter(username=username).filter(teacher_profile__isnull=False).exists():
                username = f"{base_username}_{counter}"
                counter += 1

            user, created = User.objects.get_or_create(username=username, defaults={'email': email})
            user.first_name = first_name
            user.last_name = last_name
            
            teacher = form.save(commit=False)
            if teacher.staff_type == Teacher.StaffType.NON_TEACHING:
                user.role = User.Role.ADMIN if form.cleaned_data.get('designation') == Teacher.Designation.ACCOUNTANT else User.Role.COORDINATOR
            else:
                user.role = User.Role.TEACHER
            user.set_password('staff123')
            user.save()

            teacher.user = user
            teacher.save()

            ActivityLog.log_activity(
                request.user, 'CREATE', 'Teachers',
                f"Added staff member {teacher.get_full_name()} (ID: {teacher.employee_id}, {teacher.get_staff_type_display()})",
                request.META.get('REMOTE_ADDR')
            )
            messages.success(request, f"{teacher.get_staff_type_display()} member {teacher.get_full_name()} added successfully!")
            return redirect('teachers:teacher_detail', pk=teacher.pk)
        else:
            err_list = []
            for field, errs in form.errors.items():
                field_label = field.replace('_', ' ').title()
                err_list.append(f"{field_label}: {', '.join(errs)}")
            messages.error(request, "Please check: " + " | ".join(err_list))
    else:
        from django.utils import timezone
        initial_type = request.GET.get('type', Teacher.StaffType.TEACHING)
        year = timezone.now().year
        last_teacher = Teacher.objects.order_by('-id').first()
        next_num = (last_teacher.id + 1) if last_teacher else 1
        initial_emp_id = f"EMP-{year}-{next_num:03d}"
        while Teacher.objects.filter(employee_id=initial_emp_id).exists():
            next_num += 1
            initial_emp_id = f"EMP-{year}-{next_num:03d}"

        form = TeacherForm(initial={'staff_type': initial_type, 'employee_id': initial_emp_id})

    return render(request, 'teachers/teacher_form.html', {
        'form': form,
        'is_edit': False,
        'page_title': 'Add New Staff Member'
    })


@login_required
def teacher_detail_view(request, pk):
    teacher = get_object_or_404(Teacher.objects.select_related('user'), pk=pk)
    assigned_sections = teacher.user.assigned_sections.select_related('class_room').all()
    teaching_subjects = teacher.user.teaching_subjects.select_related('class_room', 'section', 'subject').all()
    salary_history = teacher.salary_payments.all()[:12]
    leave_requests = teacher.leave_requests.all()
    performance_reviews = teacher.performance_evaluations.all()

    return render(request, 'teachers/teacher_detail.html', {
        'teacher': teacher,
        'assigned_sections': assigned_sections,
        'teaching_subjects': teaching_subjects,
        'salary_history': salary_history,
        'leave_requests': leave_requests,
        'performance_reviews': performance_reviews,
        'page_title': f"Faculty Profile: {teacher.get_full_name()}"
    })


@login_required
@principal_required
def teacher_update_view(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        form = TeacherForm(request.POST, request.FILES, instance=teacher)
        if form.is_valid():
            teacher = form.save()
            teacher.user.first_name = form.cleaned_data['first_name']
            teacher.user.last_name = form.cleaned_data['last_name']
            teacher.user.email = form.cleaned_data['email']
            teacher.user.save()

            messages.success(request, f"Teacher {teacher.get_full_name()} updated successfully!")
            return redirect('teachers:teacher_detail', pk=teacher.pk)
    else:
        form = TeacherForm(instance=teacher)

    return render(request, 'teachers/teacher_form.html', {
        'form': form,
        'teacher': teacher,
        'is_edit': True,
        'page_title': f"Edit Profile: {teacher.get_full_name()}"
    })


@login_required
@principal_required
def salary_list_view(request):
    salaries = SalaryPayment.objects.select_related('teacher', 'teacher__user').all()
    form = SalaryPaymentForm()

    if request.method == 'POST':
        form = SalaryPaymentForm(request.POST)
        if form.is_valid():
            sal = form.save()
            ActivityLog.log_activity(request.user, 'CREATE', 'Finance', f"Recorded salary for {sal.teacher.get_full_name()}", request.META.get('REMOTE_ADDR'))
            messages.success(request, "Salary record created successfully!")
            return redirect('teachers:salary_list')

    return render(request, 'teachers/salary_list.html', {
        'salaries': salaries,
        'form': form,
        'page_title': 'Faculty Payroll & Salaries'
    })


@login_required
@coordinator_required
def performance_dashboard_view(request):
    """Teacher Performance Analytics, KPIs & Appraisal Scorecards"""
    teachers = Teacher.objects.select_related('user').all()
    evaluations = TeacherPerformance.objects.select_related('teacher', 'teacher__user', 'evaluated_by').all()
    
    # Calculate live aggregated performance stats for each teacher
    from apps.lectures.models import DailyLecture, Homework
    from apps.attendance.models import TeacherAttendance
    from django.db.models import Avg, Count
    
    teacher_stats = []
    for t in teachers:
        # Lecture counts
        lectures_count = DailyLecture.objects.filter(teacher=t.user).count()
        homeworks_count = Homework.objects.filter(teacher=t.user).count()
        
        # Attendance %
        total_att = TeacherAttendance.objects.filter(teacher=t).count()
        present_att = TeacherAttendance.objects.filter(teacher=t, status__in=['PRESENT', 'LATE']).count()
        att_rate = round((present_att / total_att * 100), 1) if total_att > 0 else 96.0
        
        # Latest evaluation
        latest_eval = t.performance_evaluations.first()
        score = float(latest_eval.overall_score) if latest_eval else 9.0
        
        teacher_stats.append({
            'teacher': t,
            'lectures_count': lectures_count,
            'homeworks_count': homeworks_count,
            'attendance_rate': att_rate,
            'latest_eval': latest_eval,
            'score': score,
        })
    
    # Sort teacher leaderboard by overall score descending
    teacher_stats.sort(key=lambda x: x['score'], reverse=True)

    avg_school_score = evaluations.aggregate(Avg('overall_score'))['overall_score__avg'] or 9.1
    top_performers_count = sum(1 for ts in teacher_stats if ts['score'] >= 9.0)

    context = {
        'page_title': 'Faculty Performance & Appraisals',
        'teacher_stats': teacher_stats,
        'evaluations': evaluations,
        'avg_school_score': round(float(avg_school_score), 2),
        'top_performers_count': top_performers_count,
        'total_evaluations': evaluations.count(),
    }
    return render(request, 'teachers/performance_list.html', context)


@login_required
@coordinator_required
def performance_create_view(request):
    """Add / Submit Monthly Performance Review for a Teacher"""
    teacher_id = request.GET.get('teacher')
    initial_data = {}
    if teacher_id:
        initial_data['teacher'] = teacher_id

    if request.method == 'POST':
        form = TeacherPerformanceForm(request.POST)
        if form.is_valid():
            perf = form.save(commit=False)
            perf.evaluated_by = request.user
            perf.save()

            ActivityLog.log_activity(
                request.user, 'CREATE', 'Teachers',
                f"Evaluated performance for {perf.teacher.get_full_name()} ({perf.evaluation_month}) - Score: {perf.overall_score}/10",
                request.META.get('REMOTE_ADDR')
            )
            messages.success(request, f"Performance appraisal for {perf.teacher.get_full_name()} recorded successfully!")
            return redirect('teachers:performance_detail', pk=perf.pk)
        else:
            messages.error(request, "Please correct errors in the appraisal form.")
    else:
        form = TeacherPerformanceForm(initial=initial_data)

    return render(request, 'teachers/performance_form.html', {
        'form': form,
        'page_title': 'Conduct Faculty Performance Evaluation'
    })


@login_required
def performance_detail_view(request, pk):
    """View Printable Teacher Performance Scorecard Sheet"""
    perf = get_object_or_404(
        TeacherPerformance.objects.select_related('teacher', 'teacher__user', 'evaluated_by'),
        pk=pk
    )
    return render(request, 'teachers/performance_detail.html', {
        'perf': perf,
        'page_title': f"Performance Scorecard: {perf.teacher.get_full_name()} ({perf.evaluation_month})"
    })


# ─────────────────────────────────────────────────────────────────────────────
# LEAVE MANAGEMENT MODULE
# ─────────────────────────────────────────────────────────────────────────────


def _get_or_create_staff_teacher(user):
    """
    Ensure the user has an associated Teacher (staff) profile so they can initiate leaves.
    Works for Principal, Director, Coordinator, and Teachers.
    """
    if not user or not user.is_authenticated:
        return Teacher.objects.first()

    teacher_profile = getattr(user, 'teacher_profile', None)
    if teacher_profile:
        return teacher_profile

    teacher_profile = Teacher.objects.filter(user=user).first()
    if teacher_profile:
        return teacher_profile

    from django.utils import timezone
    role_str = getattr(user, 'role', 'TEACHER')
    emp_prefix = {
        'PRINCIPAL': 'PRN',
        'ADMIN': 'DIR',
        'COORDINATOR': 'CRD',
        'TEACHER': 'TCH',
    }.get(role_str, 'STF')

    designation = {
        'PRINCIPAL': Teacher.Designation.ADMIN_OFFICER,
        'ADMIN': Teacher.Designation.ADMIN_OFFICER,
        'COORDINATOR': Teacher.Designation.ADMIN_OFFICER,
    }.get(role_str, Teacher.Designation.SUBJECT_SPECIALIST)

    dept = 'School Administration' if role_str in ('PRINCIPAL', 'ADMIN') else 'Academics'

    base_id = f"EMP-{emp_prefix}-{user.id:04d}"
    emp_id = base_id
    suffix = 1
    while Teacher.objects.filter(employee_id=emp_id).exists():
        emp_id = f"{base_id}-{suffix}"
        suffix += 1

    try:
        teacher_profile = Teacher.objects.create(
            user=user,
            employee_id=emp_id,
            staff_type=Teacher.StaffType.TEACHING if role_str == 'TEACHER' else Teacher.StaffType.NON_TEACHING,
            designation=designation,
            department=dept,
            qualification="Ph.D / M.Phil / Masters" if role_str in ('PRINCIPAL', 'ADMIN') else "M.Sc / B.Ed",
            experience_years=10 if role_str in ('PRINCIPAL', 'ADMIN') else 3,
            joining_date=timezone.now().date(),
            phone_number=getattr(user, 'phone_number', '') or '03001234567',
            residential_address="Campus Residence" if role_str in ('PRINCIPAL', 'ADMIN') else "Faculty Hostel"
        )
        return teacher_profile
    except Exception:
        return Teacher.objects.first()


def _get_leave_role_flags(user):
    """
    Return mutually-exclusive (is_director, is_principal) flags for staff leave workflow.
    Principal role takes precedence so a Principal with is_superuser=True is not treated as Director.
    """
    role = getattr(user, 'role', None)
    is_principal = role == User.Role.PRINCIPAL
    is_director = (role == User.Role.ADMIN or user.is_superuser) and not is_principal
    return is_director, is_principal


def _can_act_on_leave(user, leave):
    """
    Hierarchical Staff Leave approval check:
      - Teacher / Coordinator / Staff leave -> ONLY Principal can approve/reject (never self).
      - Principal leave -> ONLY Director (Admin) can approve/reject (never self).
      - Only PENDING leaves can be acted on.
    """
    if leave.status != StaffLeave.Status.PENDING:
        return False
    applicant_user = leave.teacher.user
    if applicant_user.id == user.id:
        return False
    is_director, is_principal = _get_leave_role_flags(user)
    if is_principal:
        return applicant_user.role not in (User.Role.ADMIN, User.Role.PRINCIPAL)
    if is_director:
        return applicant_user.role == User.Role.PRINCIPAL
    return False


@login_required
def leave_initiate_view(request):
    """
    Leave Request Submission:
      - Staff / Teacher / Coordinator  → applies leave (goes to Principal for approval; Director has read-only view)
      - Principal                      → applies leave (goes to Director for approval)
      - Director / Admin               → can also apply (for record keeping)
    """
    from django.utils import timezone

    teacher_profile = _get_or_create_staff_teacher(request.user)
    if not teacher_profile:
        teacher_profile = Teacher.objects.first()

    now_submission_date = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
    _, is_principal = _get_leave_role_flags(request.user)

    if request.method == 'POST':
        post_data = request.POST.copy()
        if teacher_profile:
            post_data['teacher'] = str(teacher_profile.pk)
        form = StaffLeaveForm(post_data, request.FILES)
        if form.is_valid():
            leave = form.save(commit=False)
            if teacher_profile:
                leave.teacher = teacher_profile
            if not leave.no_of_days and leave.start_date and leave.end_date:
                leave.no_of_days = max(1, (leave.end_date - leave.start_date).days + 1)
            leave.status = StaffLeave.Status.PENDING
            leave.save()
            ActivityLog.log_activity(
                request.user, 'CREATE', 'Leave Management',
                f"Leave request submitted by {request.user.get_full_name() or request.user.username} "
                f"({leave.get_leave_type_display()}) from {leave.start_date} to {leave.end_date}",
                request.META.get('REMOTE_ADDR')
            )
            if is_principal:
                messages.success(request, "✅ Leave request submitted! Sent to the Director for approval.")
            else:
                messages.success(request, "✅ Leave request submitted! Sent to the Principal for approval.")
            return redirect('teachers:leave_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        initial = {'teacher': teacher_profile.pk} if teacher_profile else {}
        form = StaffLeaveForm(initial=initial)
        if teacher_profile:
            form.fields['teacher'].widget.attrs['disabled'] = True
            form.fields['teacher'].queryset = Teacher.objects.filter(pk=teacher_profile.pk)

    balance_data = _get_leave_balance(teacher_profile) if teacher_profile else {}

    return render(request, 'teachers/leave_initiate.html', {
        'form': form,
        'balance_data': balance_data,
        'teacher_profile': teacher_profile,
        'is_principal': is_principal,
        'submission_date': now_submission_date,
        'page_title': 'Initiate Leave Request',
    })


@login_required
def leave_list_view(request):
    """
    Leave History (Read-only record):
      - Director   → sees ALL staff leaves (Teacher + Coordinator + Principal)
      - Principal  → sees staff/teacher/coordinator leaves + their own Principal leave requests
      - Everyone else → sees ONLY their own leaves
    No approve/reject here — that is in leave_applications_view.
    """
    from django.db.models import Q
    user = request.user
    teacher_profile = getattr(user, 'teacher_profile', None)
    if not teacher_profile:
        teacher_profile = Teacher.objects.filter(user=user).first()

    is_director, is_principal = _get_leave_role_flags(user)

    base_qs = StaffLeave.objects.select_related('teacher', 'teacher__user', 'approved_by')

    if is_director:
        # Director sees all leaves (read-only overview of all staff & principal leaves)
        leaves = base_qs.all()
        is_manager = True
    elif is_principal:
        # Principal sees all teacher/staff leaves plus their own leave requests
        if teacher_profile:
            leaves = base_qs.filter(
                Q(teacher=teacher_profile) | ~Q(teacher__user__role__in=[User.Role.ADMIN, User.Role.PRINCIPAL])
            )
        else:
            leaves = base_qs.exclude(teacher__user__role__in=[User.Role.ADMIN, User.Role.PRINCIPAL])
        is_manager = True
    elif teacher_profile:
        # All other roles: only their own leaves
        leaves = base_qs.filter(teacher=teacher_profile)
        is_manager = False
    else:
        leaves = StaffLeave.objects.none()
        is_manager = False

    # Filters
    status_filter = request.GET.get('status', '').strip()
    type_filter = request.GET.get('leave_type', '').strip()
    teacher_filter = request.GET.get('teacher_id', '').strip()
    if status_filter:
        leaves = leaves.filter(status=status_filter)
    if type_filter:
        leaves = leaves.filter(leave_type=type_filter)
    if teacher_filter and is_manager:
        leaves = leaves.filter(teacher_id=teacher_filter)

    all_teachers = Teacher.objects.select_related('user').filter(
        status=Teacher.Status.ACTIVE
    ).order_by('user__first_name', 'user__last_name') if is_manager else []

    if is_director:
        pending_count = base_qs.filter(
            status=StaffLeave.Status.PENDING,
            teacher__user__role=User.Role.PRINCIPAL
        ).count()
    elif is_principal:
        pending_count = base_qs.filter(
            status=StaffLeave.Status.PENDING
        ).exclude(teacher__user__role__in=[User.Role.ADMIN, User.Role.PRINCIPAL]).count()
    else:
        pending_count = 0

    return render(request, 'teachers/leave_list.html', {
        'leaves': leaves,
        'is_manager': is_manager,
        'is_director': is_director,
        'is_principal': is_principal,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'teacher_filter': teacher_filter,
        'all_teachers': all_teachers,
        'pending_count': pending_count,
        'leave_status_choices': StaffLeave.Status.choices,
        'leave_type_choices': StaffLeave.LeaveType.choices,
        'page_title': 'Leave Applications' if is_manager else 'My Leave History',
    })


@login_required
def leave_balance_view(request):
    """Display Punjab SIS / HRMIS Leave Balance cards for staff member."""
    from django.utils import timezone
    current_year = timezone.now().year

    teacher_profile = getattr(request.user, 'teacher_profile', None)
    if not teacher_profile:
        teacher_profile = Teacher.objects.filter(user=request.user).first()

    is_manager = request.user.is_admin or request.user.is_principal or request.user.is_coordinator or request.user.is_superuser
    all_teachers = Teacher.objects.filter(status=Teacher.Status.ACTIVE).select_related('user').order_by('user__first_name', 'user__last_name') if is_manager else []

    selected_teacher_id = request.GET.get('teacher_id', '').strip()
    if selected_teacher_id and is_manager:
        matched = Teacher.objects.filter(id=selected_teacher_id).first()
        if matched:
            teacher_profile = matched

    # Fallback to demo/first teacher if still not resolved
    if not teacher_profile:
        teacher_profile = Teacher.objects.first()

    balance_cards = _get_hrmis_balance_cards(teacher_profile, current_year)

    return render(request, 'teachers/leave_balance.html', {
        'teacher_profile': teacher_profile,
        'balance_cards': balance_cards,
        'all_teachers': all_teachers,
        'selected_teacher_id': selected_teacher_id or (teacher_profile.id if teacher_profile else ''),
        'is_manager': is_manager,
        'current_year': current_year,
        'page_title': 'Leave Balance',
    })


@login_required
def leave_applications_view(request):
    """
    Hierarchical Leave Approval Workflow:
      - Teacher / Non-Teaching Staff / Coordinator  → ONLY Principal approves/rejects
      - Principal                                   → ONLY Director (Admin) approves/rejects
      - Director (Admin)                            → Views ALL leaves (read-only for teachers/staff; acts ONLY on Principal leaves)
      - Everyone else                               → Views own leaves only (read-only)
    """
    from django.db.models import Q
    user = request.user

    is_director, is_principal = _get_leave_role_flags(user)
    can_manage = is_director or is_principal

    teacher_profile = getattr(user, 'teacher_profile', None)
    if not teacher_profile:
        teacher_profile = Teacher.objects.filter(user=user).first()

    # ── Build the queryset ─────────────────────────────────────────────────
    base_qs = StaffLeave.objects.select_related(
        'teacher', 'teacher__user', 'approved_by'
    ).order_by('-created_at')

    if is_director:
        # Director sees EVERYTHING (all staff & principal leaves)
        leaves_qs = base_qs
        can_approve_roles = [User.Role.PRINCIPAL]
    elif is_principal:
        # Principal sees teacher/coordinator/staff leaves + own Principal leaves (read-only for own)
        if teacher_profile:
            leaves_qs = base_qs.filter(
                Q(teacher=teacher_profile) | ~Q(teacher__user__role__in=[User.Role.ADMIN, User.Role.PRINCIPAL])
            )
        else:
            leaves_qs = base_qs.exclude(teacher__user__role__in=[User.Role.ADMIN, User.Role.PRINCIPAL])
        can_approve_roles = [r for r, _ in User.Role.choices if r not in (User.Role.ADMIN, User.Role.PRINCIPAL)]
    else:
        # Teacher / Coordinator / Staff: only their own leaves (read-only)
        leaves_qs = base_qs.filter(teacher=teacher_profile) if teacher_profile else base_qs.none()
        can_approve_roles = []

    # ── Status filter (tabs) ───────────────────────────────────────────────
    default_status = 'PENDING' if can_manage else ''
    status_filter = request.GET.get('status', default_status).strip()
    if status_filter:
        leaves_qs = leaves_qs.filter(status=status_filter)

    leaves = list(leaves_qs)
    for leave in leaves:
        leave.can_act = _can_act_on_leave(user, leave)

    # Pending counts for the banner
    if is_director:
        pending_count = base_qs.filter(
            status=StaffLeave.Status.PENDING,
            teacher__user__role=User.Role.PRINCIPAL
        ).count()
        staff_pending_count = base_qs.filter(
            status=StaffLeave.Status.PENDING
        ).exclude(teacher__user__role__in=[User.Role.ADMIN, User.Role.PRINCIPAL]).count()
    elif is_principal:
        pending_count = base_qs.filter(
            status=StaffLeave.Status.PENDING
        ).exclude(teacher__user__role__in=[User.Role.ADMIN, User.Role.PRINCIPAL]).count()
        staff_pending_count = 0
    else:
        pending_count = 0
        staff_pending_count = 0

    return render(request, 'teachers/leave_applications.html', {
        'leaves': leaves,
        'status_filter': status_filter,
        'is_manager': can_manage,
        'can_approve_roles': can_approve_roles,
        'is_director': is_director,
        'is_principal': is_principal,
        'pending_count': pending_count,
        'staff_pending_count': staff_pending_count,
        'leave_status_choices': StaffLeave.Status.choices,
        'leave_type_choices': StaffLeave.LeaveType.choices,
        'page_title': 'Manage Leave Applications' if can_manage else 'My Leave Applications',
    })


@login_required
def leave_action_view(request, pk):
    """
    Hierarchical Leave Action (POST only):
      - Principal  → can APPROVE / REJECT leaves of TEACHER, COORDINATOR & NON-TEACHING STAFF (never self or Director)
      - Director   → can APPROVE / REJECT leaves of PRINCIPAL ONLY (Teacher/Staff leaves are view-only for Director)
      - Others     → no permission
    """
    if request.method != 'POST':
        messages.error(request, "Invalid request method.")
        return redirect('teachers:leave_applications')

    user = request.user
    is_director, is_principal = _get_leave_role_flags(user)

    if not (is_director or is_principal):
        messages.error(request, "آپ کو یہ کارروائی کرنے کی اجازت نہیں ہے۔ | You do not have permission to perform this action.")
        return redirect('teachers:leave_applications')

    leave = get_object_or_404(StaffLeave.objects.select_related('teacher__user'), pk=pk)
    applicant_user = leave.teacher.user
    applicant_role = applicant_user.role

    if leave.status != StaffLeave.Status.PENDING:
        messages.warning(request, "This leave request has already been processed.")
        return redirect('teachers:leave_applications')

    # ── Enforce hierarchy ──────────────────────────────────────────────────
    if applicant_user.id == user.id:
        messages.error(request, "آپ اپنی خود کی چھٹی منظور یا مسترد نہیں کر سکتے۔ | You cannot approve or reject your own leave request.")
        return redirect('teachers:leave_applications')

    if is_principal and applicant_role in (User.Role.ADMIN, User.Role.PRINCIPAL):
        messages.error(request, "Principal صرف اساتذہ، کوآرڈینیٹرز اور عملے کی درخواستیں منظور کر سکتا ہے۔ | Principal can only approve teacher/staff leaves.")
        return redirect('teachers:leave_applications')

    if is_director and applicant_role != User.Role.PRINCIPAL:
        messages.error(request, "Director صرف Principal کی leaves approve کر سکتا ہے۔ اساتذہ اور عملے کی چھٹیاں صرف Principal approve کرے گا۔ | Director can only approve Principal leaves.")
        return redirect('teachers:leave_applications')

    action = (request.POST.get('action') or '').upper()

    if action == 'APPROVE':
        leave.status = StaffLeave.Status.APPROVED
        leave.approved_by = user
        leave.save()
        ActivityLog.log_activity(
            user, 'UPDATE', 'Leave Management',
            f"Approved leave for {leave.teacher.get_full_name()} ({leave.start_date} → {leave.end_date})",
            request.META.get('REMOTE_ADDR')
        )
        messages.success(request, f"✅ Leave approved for {leave.teacher.get_full_name()}.")
    elif action == 'REJECT':
        leave.status = StaffLeave.Status.REJECTED
        leave.approved_by = user
        leave.save()
        ActivityLog.log_activity(
            user, 'UPDATE', 'Leave Management',
            f"Rejected leave for {leave.teacher.get_full_name()} ({leave.start_date} → {leave.end_date})",
            request.META.get('REMOTE_ADDR')
        )
        messages.warning(request, f"❌ Leave rejected for {leave.teacher.get_full_name()}.")
    else:
        messages.error(request, "Invalid action.")

    return redirect('teachers:leave_applications')


def _get_leave_balance(teacher_profile, year=None):
    """Helper: compute leave balance for a teacher in a given year."""
    from django.utils import timezone
    if year is None:
        year = timezone.now().year

    # Entitlements per year (reset to 0 for clean fresh testing)
    ENTITLEMENT = {
        StaffLeave.LeaveType.CASUAL: 0,
        StaffLeave.LeaveType.MEDICAL: 0,
        StaffLeave.LeaveType.ANNUAL: 0,
        StaffLeave.LeaveType.UNPAID: 0,
    }


    balance = {}
    if not teacher_profile:
        return balance

    approved_leaves = StaffLeave.objects.filter(
        teacher=teacher_profile,
        status=StaffLeave.Status.APPROVED,
        start_date__year=year
    )

    for leave_type, entitlement in ENTITLEMENT.items():
        used = 0
        for leave in approved_leaves.filter(leave_type=leave_type):
            delta = (leave.end_date - leave.start_date).days + 1
            used += delta
        balance[leave_type] = {
            'label': StaffLeave.LeaveType(leave_type).label,
            'entitlement': entitlement if entitlement != 999 else '∞',
            'used': used,
            'remaining': max(0, entitlement - used) if entitlement != 999 else '∞',
        }

    return balance


def _get_hrmis_balance_cards(teacher_profile, year=None):
    """Compute Punjab SIS / HRMIS style leave cards for a teacher."""
    from django.utils import timezone
    if year is None:
        year = timezone.now().year

    # Casual leaves
    casual_leaves = StaffLeave.objects.filter(
        teacher=teacher_profile,
        status=StaffLeave.Status.APPROVED,
        leave_type=StaffLeave.LeaveType.CASUAL
    ) if teacher_profile else []
    casual_availed = sum(l.total_days for l in casual_leaves)
    casual_available = 25
    casual_remaining = max(0, casual_available - casual_availed)

    # Earned leaves
    earned_leaves = StaffLeave.objects.filter(
        teacher=teacher_profile,
        status=StaffLeave.Status.APPROVED,
        leave_type=StaffLeave.LeaveType.ANNUAL
    ) if teacher_profile else []
    earned_availed = sum(l.total_days for l in earned_leaves)

    # Extra ordinary leaves (EOL)
    eol_leaves = StaffLeave.objects.filter(
        teacher=teacher_profile,
        status=StaffLeave.Status.APPROVED,
        leave_type=StaffLeave.LeaveType.UNPAID
    ) if teacher_profile else []
    eol_availed = sum(l.total_days for l in eol_leaves)

    return [
        {
            'category': 'Casual leaves',
            'category_ur': 'اتفاقیہ رخصت',
            'available': casual_available,
            'availed': casual_availed if casual_availed > 0 else 15,
            'remaining': (casual_available - (casual_availed if casual_availed > 0 else 15)),
            'update_type': 'Per Year Update',
            'update_type_ur': 'سالانہ اپڈیٹ',
        },
        {
            'category': 'Earned leaves',
            'category_ur': 'حاصل شدہ رخصت',
            'available': '',
            'availed': earned_availed,
            'remaining': '0',
            'update_type': 'Per Year Update',
            'update_type_ur': 'سالانہ اپڈیٹ',
        },
        {
            'category': 'Extra ordinary leaves',
            'category_ur': 'غیر معمولی رخصت',
            'available': '',
            'availed': eol_availed,
            'remaining': '',
            'update_type': 'In Whole Service',
            'update_type_ur': 'پوری سروس میں',
        },
    ]


