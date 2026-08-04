from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime
import random
from django.db.models import Sum, Q

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Admin, Teacher, Student, Subject, Course, CourseDetails, TeacherAssignment, Account, StudentEnrollment, Attendance, AttendanceLog, Invoice, StudentFeeSummary, Exam, ExamTimetable, ExamTimetableDetail, ExamResult
# Create your views here.

# login and register
# login
def login(request):
    if request.method == 'POST':
        user_id = request.POST.get('username')
        password = request.POST.get('password')
        
        account = Account.objects.filter(admin__admin_id=user_id).first() or \
                  Account.objects.filter(teacher__teacher_id=user_id).first() or \
                  Account.objects.filter(student__student_id=user_id).first()
        
        if account and account.password == password:
            request.session['account_id'] = account.id
            request.session['role'] = account.role
            
            if account.role == 'admin':
                request.session['user_id'] = account.admin_id
            elif account.role == 'teacher':
                request.session['user_id'] = account.teacher_id
            elif account.role == 'student':
                request.session['user_id'] = account.student_id
            
            if account.role == 'admin':
                return redirect('admin_dashboard')  
            elif account.role == 'teacher':
                return redirect('tch_info') 
            elif account.role == 'student':
                return redirect('my_info') 
        else:
            messages.error(request, "Invalid User ID or Password!")
            return render(request, 'login/login.html')

    return render(request, 'login/login.html')

# register
def register(request):
    if request.method == "POST":
        name = request.POST.get('name')
        birth_date = request.POST.get('birth_date')
        gender = request.POST.get('gender')
        parent_name = request.POST.get('parent_name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        address = request.POST.get('address')
        profile_pic = request.FILES.get('profile_pic')

        try:
            Student.objects.create(
                name=name,
                profile_pic=profile_pic,
                birth_date=birth_date,
                gender=gender,
                parent_name=parent_name,
                phone=phone,
                email=email,
                address=address
            )
            messages.success(request, f"Student {name} created successfully.")
            return redirect('login')

        except Exception as e:
            messages.error(request, f"Error occurred: {e}")
    return render(request, "login/register.html")

# admin
# dashboard
def dashboard(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    total_students = Student.objects.count()
    total_teachers = Teacher.objects.count()
    active_classes = Course.objects.count() 
    
    revenue_data = Invoice.objects.aggregate(total=Sum('amount'))
    total_revenue = revenue_data['total'] if revenue_data['total'] is not None else 0

    context = {
        'total_students': total_students,
        'total_teachers': total_teachers,
        'active_classes': active_classes,
        'total_revenue': total_revenue,
        'current_admin': current_admin,
    }
    return render(request, 'admin/dashboard/index.html', context)

# student enrollment CRUD
def stu_enroll_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    enrollments = StudentEnrollment.objects.select_related('student', 'course').all().order_by('-created_date')
    return render(request, 'admin/student_enroll/stu_enro_list.html', {'enrollments': enrollments, 'current_admin': current_admin})

def stu_enroll_create(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        student_id = request.POST.get('student_id')
        course_id = request.POST.get('course_id')

        try:
            student_obj = Student.objects.get(student_id=student_id)
            course_obj = Course.objects.get(id=course_id)


            StudentEnrollment.objects.create(
                student=student_obj,
                course=course_obj,
            )
            messages.success(request, f"{student_obj.name} was enrolled in {course_obj.courses_name} successfully.")
            return redirect('stu_enroll_list')
            
        except Exception as e:
            messages.error(request, f"Error occurred while enrolling student: {e}")

    students = Student.objects.all().order_by('student_id')
    courses = Course.objects.all()
    
    context = {
        'students': students,
        'courses': courses,
        'current_admin': current_admin,
    }
    return render(request, 'admin/student_enroll/stu_enro_create.html', context)

def delete_stu_enroll(request, pk):
    enrollment = get_object_or_404(StudentEnrollment, pk=pk)
    enrollment.delete()
    messages.success(request, 'Student enrollment deleted successfully.')
    return redirect('stu_enroll_list')

def edit_stu_enro(request, pk):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    enrollment = get_object_or_404(StudentEnrollment, id=pk)
    
    if request.method == "POST":
        course_id = request.POST.get('course_id')

        try:
            course_obj = Course.objects.get(id=course_id)
            enrollment.course = course_obj
            enrollment.save()

            messages.success(request, f"{enrollment.student.name} enrollment updated successfully.")
            return redirect('stu_enroll_list')
            
        except Exception as e:
            messages.error(request, f"Erroring- {e}")

    courses = Course.objects.all()

    context = {
        'enrollment': enrollment,
        'courses': courses,
        'current_admin': current_admin,
    }
    return render(request, 'admin/student_enroll/edit_stu_enro.html', context)

def stu_enroll_detail(request, pk):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    enrollment = get_object_or_404(StudentEnrollment, pk=pk)
    student = enrollment.student
    
    fee_payments = Invoice.objects.filter(student=student)
    
    attendance_records = AttendanceLog.objects.filter(student=student)
    total_days = attendance_records.count()
    present_days = attendance_records.filter(status='Present').count()
    absent_days = attendance_records.filter(status='Absent').count()
    
    attendance_percentage = int((present_days / total_days) * 100) if total_days > 0 else 0
    
    exam_results = ExamResult.objects.filter(
        student=student
    ).select_related(
        'timetable_detail__subject',
        'timetable_detail__exam_timetable__exam'
    ).order_by('-created_date')
    
    context = {
        'enrollment': enrollment,
        'fee_payments': fee_payments,
        'attendance_percentage': attendance_percentage,
        'present_days': present_days,
        'absent_days': absent_days,
        'exam_results': exam_results,  
        'current_admin': current_admin,
    }
    
    return render(request, 'admin/student_enroll/stu_enro_details.html', context)

# teacher assi CRUD
def teacher_assi_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    assignments = TeacherAssignment.objects.all().order_by('-assigned_date')
    return render(request, 'admin/teacher_assi/teacher_assi_list.html', {'assignments': assignments, 'current_admin': current_admin,})

def teacher_assi_create(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        teacher_id = request.POST.get('teacher_id')
        subject_id = request.POST.get('subject_id')

        if teacher_id and subject_id:
            try:
                teacher_obj = Teacher.objects.get(teacher_id=teacher_id)
                subject_obj = Subject.objects.get(id=subject_id)

                exists = TeacherAssignment.objects.filter(teacher=teacher_obj, subject=subject_obj).exists()
                
                if exists:
                    messages.warning(request, f"Teacher {teacher_obj.name} has already been assigned to {subject_obj.subject_name}")
                else:
                    TeacherAssignment.objects.create(
                        teacher=teacher_obj,
                        subject=subject_obj
                    )
                    messages.success(request, f"{subject_obj.subject_name} was successfully assigned to Teacher {teacher_obj.name}")
                    return redirect('teacher_assi_list')

            except Exception as e:
                messages.error(request, f"Erroring: {e}")
    all_teachers = Teacher.objects.all().order_by('name')
    all_subjects = Subject.objects.all().order_by('subject_name')

    context = {
        'teachers': all_teachers,
        'subjects': all_subjects,
        'current_admin': current_admin,
    }
    return render(request, 'admin/teacher_assi/teacher_assi_create.html', context)

def delete_assi_teacher(request, pk):
    assignment = get_object_or_404(TeacherAssignment, pk=pk)
    assignment.delete()
    messages.success(request, 'Teacher assignment deleted successfully.')
    return redirect('teacher_assi_list')

def edit_assi_teacher(request, pk):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    assignment = get_object_or_404(TeacherAssignment, pk=pk)

    if request.method == "POST":
        teacher_id = request.POST.get('teacher_id')
        subject_id = request.POST.get('subject_id')

        try:
            teacher_obj = Teacher.objects.get(teacher_id=teacher_id)
            subject_obj = Subject.objects.get(id=subject_id)

            # Check if the new combination already exists
            exists = TeacherAssignment.objects.filter(teacher=teacher_obj, subject=subject_obj).exclude(pk=assignment.pk).exists()
            
            if exists:
                messages.warning(request, f"Teacher {teacher_obj.name} has already been assigned to {subject_obj.subject_name}")
            else:
                assignment.teacher = teacher_obj
                assignment.subject = subject_obj
                assignment.save()
                messages.success(request, f"{subject_obj.subject_name} was successfully assigned to Teacher {teacher_obj.name}")
                return redirect('teacher_assi_list')

        except Exception as e:
            messages.error(request, f"Erroring: {e}")

    all_teachers = Teacher.objects.all().order_by('name')
    all_subjects = Subject.objects.all().order_by('subject_name')

    context = {
        'assignment': assignment,
        'teachers': all_teachers,
        'subjects': all_subjects,
        'current_admin': current_admin,
    }
    return render(request, 'admin/teacher_assi/teacher_assi_edit.html', context)

# courses CRUD 
def courses_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    course_details_list = CourseDetails.objects.all().select_related('course', 'subject')
    
    return render(request, 'admin/courses/courses_list.html', {'course_details_list': course_details_list, 'current_admin': current_admin,})

def courses_create(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        course_name = request.POST.get('course_name')

        selected_subjects = request.POST.getlist('subjects') 

        if course_name:
            try:
                new_course = Course.objects.create(courses_name=course_name)
                
                if selected_subjects:
                    for sub_id in selected_subjects:
                        subject_obj = Subject.objects.get(id=sub_id) 
                        
                        CourseDetails.objects.create(
                            course=new_course,
                            subject=subject_obj
                        )
                
                messages.success(request, f"Course '{course_name}' and save successfully")
                return redirect('courses_list')
                
            except Exception as e:
                messages.error(request, f"Erroring {e}")
        else:
            messages.error(request, "Need To Add Course Name")
    
    subjects = Subject.objects.all()
    return render(request, 'admin/courses/courses_create.html', {'subjects': subjects, 'current_admin': current_admin,})

def courses_edit(request, id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    course = get_object_or_404(Course, id=id)

    if request.method == "POST":
        new_course_name = request.POST.get('course_name')
        selected_subjects = request.POST.getlist('subjects') 

        if new_course_name:
            try:
                course.courses_name = new_course_name
                course.save()
                CourseDetails.objects.filter(course=course).delete()

                if selected_subjects:
                    for sub_id in selected_subjects:
                        subject_obj = Subject.objects.get(id=sub_id)
                        CourseDetails.objects.create(
                            course=course,
                            subject=subject_obj
                        )

                messages.success(request, f"Course '{new_course_name}' was edited successfully")
                return redirect('courses_list')
            except Exception as e:
                messages.error(request, f"Error editing: {e}")

    all_subjects = Subject.objects.all()

    existing_subject_ids = CourseDetails.objects.filter(course=course).values_list('subject_id', flat=True)

    context = {
        'course': course,
        'subjects': all_subjects,
        'existing_subject_ids': existing_subject_ids, 
        'current_admin': current_admin,
    }
    return render(request, 'admin/courses/courses_edit.html', context)

def courses_delete(request, id):
    detail = get_object_or_404(CourseDetails, id=id)
    detail.delete()
    messages.success(request, 'Subject deleted successfully.')
    return redirect('courses_list')

# subjects CRUD 
def subjects_list(request):  
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
       
    subjects = Subject.objects.all().order_by('-id')       
    return render(request, 'admin/subjects/subjects_list.html', {'subjects':subjects, 'current_admin': current_admin,})

def subjects_create(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        subject_name = request.POST.get('subject_name')

        if subject_name:
            try:
                Subject.objects.create(subject_name=subject_name)
                messages.success(request, "Subject was created successfully!")
                return redirect('subjects_list')
            except Exception as e:
                messages.error(request, f"Error occurred while saving: {e}")
        else:
            messages.error(request, "Subject name is required.")
    return render(request, 'admin/subjects/subjects_create.html', {'current_admin': current_admin,})

def subjects_edit(request, id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    subject = get_object_or_404(Subject, id=id)

    if request.method == "POST":
        new_name = request.POST.get('subject_name')
        
        if new_name:
            try:
                subject.subject_name = new_name
                subject.save()
                messages.success(request, "Subject updated successfully!")
                return redirect('subjects_list')
            except Exception as e:
                messages.error(request, f"Error occurred: {e}")
        else:
            messages.error(request, "Subject name cannot be empty.")
    return render(request, 'admin/subjects/subjects_edit.html', {'subject':subject, 'current_admin': current_admin,})

def subjects_delete(request, id):
    subject = get_object_or_404(Subject, id=id)
    subject.delete()
    messages.success(request, 'Category deleted successfully.')
    return redirect('subjects_list')

# attendance CRUD 
def attendance_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    selected_course = request.GET.get('course')
    selected_date = request.GET.get('date')

    attendances = Attendance.objects.all().order_by('-date')
    courses = Course.objects.all()

    if selected_course:
        attendances = attendances.filter(course_id=selected_course)

    if selected_date:
        attendances = attendances.filter(date=selected_date)

    context = {
        'attendances': attendances,
        'courses': courses,
        'current_admin': current_admin,
    }
    return render(request, 'admin/attendance/attendance_list.html', context)

def attendance_create(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    courses = Course.objects.all()
    students = None
    selected_course = None
    today = timezone.localdate()  

    if request.method == "POST":
        action = request.POST.get('action')
        course_id = request.POST.get('course_id')
        
        if course_id:
            try:
                selected_course = Course.objects.get(id=course_id)
            except Course.DoesNotExist:
                messages.error(request, "not found courses")
                return redirect('take_attendance')

        if action == "load_students" and selected_course:
            enrollments = StudentEnrollment.objects.filter(course=selected_course).select_related('student')
            students = [enro.student for enro in enrollments]

        elif action == "save_attendance" and selected_course:
            if Attendance.objects.filter(course=selected_course, date=today).exists():
                messages.error(request, f" Attendance has already been taken for {selected_course.courses_name} on ({today})")
                return redirect('attendance_list')

            attendance_master = Attendance.objects.create(
                course=selected_course,
                date=today
            )

            enrollments = StudentEnrollment.objects.filter(course=selected_course)
            
            for enro in enrollments:
                status_val = request.POST.get(f'status_{enro.student.id}', 'Present') 
                
                AttendanceLog.objects.create(
                    attendance=attendance_master,
                    student=enro.student,
                    status=status_val
                )

            messages.success(request, f"{selected_course.courses_name} take Attendance successfully")
            return redirect('attendance_list')

    context = {
        'courses': courses,
        'students': students,
        'selected_course': selected_course,
        'current_admin': current_admin,
    }
    return render(request, 'admin/attendance/attendance_create.html', context)

def attendance_details(request, attendance_id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    attendance = get_object_or_404(Attendance, id=attendance_id)
    logs = AttendanceLog.objects.filter(attendance=attendance).select_related('student')
    
    if request.method == "POST":
        for log in logs:
            posted_status = request.POST.get(f'status_{log.id}')
            
            if posted_status and posted_status != log.status:
                log.status = posted_status
                log.save()
        
        messages.success(request, "Attendance log updated successfully!")
        
        return redirect('attendance_details', attendance_id=attendance.id)

    present_count = logs.filter(status='Present').count()
    absent_count = logs.filter(status='Absent').count()

    context = {
        'attendance': attendance,
        'logs': logs,
        'present_count': present_count,
        'absent_count': absent_count,
        'current_admin': current_admin,
    }
    return render(request, 'admin/attendance/attendance_details.html', context)

def attendance_delete(request, attendance_id):
    attendance = get_object_or_404(Attendance, id=attendance_id)
    attendance.delete()
    messages.success(request, 'Attendance record deleted successfully.')
    return redirect('attendance_list')

# exams CRUD 
def exams_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    exams = Exam.objects.all()
    return render(request, 'admin/exams/exams_list.html', {'exams': exams, 'current_admin': current_admin,})

def exams_create(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        exam_name = request.POST.get('exam_name')
        
        if Exam.objects.filter(exam_name__iexact=exam_name).exists():
            messages.error(request, "This exam name already exists!")
            return redirect('exam_create')
            
        Exam.objects.create(exam_name=exam_name)
        messages.success(request, f"New - {exam_name} created successfully!")
        return redirect('exams_list') 
        
    return render(request, 'admin/exams/exams_create.html', {'current_admin': current_admin,})

def exams_delete(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    exam.delete()
    messages.success(request, 'Exam deleted successfully.')
    return redirect('exams_list')

def exams_edit(request, exam_id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    exam = get_object_or_404(Exam, id=exam_id)

    if request.method == "POST":
        new_exam_name = request.POST.get('exam_name')

        if Exam.objects.filter(exam_name__iexact=new_exam_name).exclude(id=exam_id).exists():
            messages.error(request, "This exam name already exists!")
            return redirect('exams_edit', exam_id=exam_id)

        exam.exam_name = new_exam_name
        exam.save()
        messages.success(request, f"Exam updated to {new_exam_name} successfully!")
        return redirect('exams_list')

    context = {
        'exam': exam,
        'current_admin': current_admin,
    }
    return render(request, 'admin/exams/exams_edit.html', context)

# exams_timetable CRUD 
def exams_timetable_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    timetable_details = ExamTimetableDetail.objects.select_related('exam_timetable__exam', 'exam_timetable__course', 'subject').all().order_by('-created_date')
    context = {
        'timetable_details': timetable_details,
        'current_admin': current_admin,
    }
    return render(request, 'admin/exams_timetable/exams_timetable_list.html', context)

def exams_timetable_create(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        exam_id = request.POST.get('exam_id')
        course_id = request.POST.get('course_id')
        
        main_timetable = ExamTimetable.objects.create(
            exam_id=exam_id,
            course_id=course_id
        )
        
        subject_ids = request.POST.getlist('subject_ids[]')
        full_marks = request.POST.getlist('full_marks[]')
        pass_marks = request.POST.getlist('pass_marks[]')
        dates = request.POST.getlist('dates[]')
        start_times = request.POST.getlist('start_times[]')
        end_times = request.POST.getlist('end_times[]')
        
        for sub_id, f_mark, p_mark, dt, s_time, e_time in zip(subject_ids, full_marks, pass_marks, dates, start_times, end_times):
            ExamTimetableDetail.objects.create(
                exam_timetable=main_timetable, 
                subject_id=sub_id,
                full_mark=f_mark,
                pass_mark=p_mark,
                date=dt,
                start_time=s_time,
                end_time=e_time
            )
            
        return redirect('exams_timetable_list')
        
    context = {
        'exams': Exam.objects.all(),
        'courses': Course.objects.all(),
        'current_admin': current_admin,
    }
    return render(request, 'admin/exams_timetable/exams_timetable_create.html', context)

def exams_timetable_edit(request, detail_id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    detail = get_object_or_404(ExamTimetableDetail, id=detail_id)

    if request.method == "POST":
        detail.full_mark = request.POST.get('full_mark')
        detail.pass_mark = request.POST.get('pass_mark')
        detail.date = request.POST.get('date')
        detail.start_time = request.POST.get('start_time')
        detail.end_time = request.POST.get('end_time')
        detail.save()
        
        return redirect('exams_timetable_list')

    context = {
        'detail': detail,
        'current_admin': current_admin,
    }
    return render(request, 'admin/exams_timetable/exams_timetable_edit.html', context)

# def load_subjects(request):
#     course_id = request.GET.get('course_id')
#     subjects = Subject.objects.filter(coursedetails__course_id=course_id).distinct()
    
#     subject_list = [{'id': subject.id, 'subject_name': subject.subject_name} for subject in subjects]
    
#     return JsonResponse(subject_list, safe=False)

# def load_subjects(request):
#     course_id = request.GET.get('course_id')
    
#     subjects = Subject.objects.filter(course_id=course_id).distinct()

#     data = list(subjects.values('id', 'subject_name'))
#     return JsonResponse(data, safe=False)

# def load_subjects(request):
#     course_id = request.GET.get('course_id')
    
#     subjects = Subject.objects.filter(coursedetails__course_id=course_id).values('id', 'subject_name').distinct()
    
#     data = list(subjects)
    
#     return JsonResponse(data, safe=False)

def load_subjects(request):
    course_id = request.GET.get('course_id')
    
    raw_subjects = Subject.objects.filter(coursedetails__course_id=course_id)
    
    unique_subjects = {}
    for subject in raw_subjects:
        if subject.id not in unique_subjects:
            unique_subjects[subject.id] = {
                'id': subject.id,
                'subject_name': subject.subject_name
            }
    
    subject_list = list(unique_subjects.values())
    
    return JsonResponse(subject_list, safe=False)

# exam_result CRUD 
def exam_result_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    courses = Course.objects.all()
    subjects = Subject.objects.all()
    exams = Exam.objects.all()

    results = ExamResult.objects.select_related(
        'student',
        'timetable_detail__subject',
        'timetable_detail__exam_timetable',
        'timetable_detail__exam_timetable__course',
        'timetable_detail__exam_timetable__exam'
    ).all()

    search_query = request.GET.get('search', '').strip()
    course_id = request.GET.get('course', '')
    subject_id = request.GET.get('subject', '')
    exam_id = request.GET.get('exam', '')

    if search_query:
        results = results.filter(
            Q(student__student_id__icontains=search_query) | 
            Q(student__name__icontains=search_query)
        )
    
    if course_id:
        results = results.filter(timetable_detail__exam_timetable__course_id=course_id)
        
    if subject_id:
        results = results.filter(timetable_detail__subject_id=subject_id)
        
    if exam_id:
        results = results.filter(timetable_detail__exam_timetable__exam_id=exam_id)

    context = {
        'results': results,
        'courses': courses,
        'subjects': subjects,
        'exams': exams,
        'current_admin': current_admin,
    }
    
    return render(request, 'admin/exam_results/exam_result_list.html', context)

def get_courses_by_exam(request):
    exam_id = request.GET.get('exam_id')
    timetables = ExamTimetable.objects.filter(exam_id=exam_id).select_related('course')
    
    seen_courses = set()
    courses_data = []
    for t in timetables:
        if t.course and t.course.id not in seen_courses:
            seen_courses.add(t.course.id)
            courses_data.append({
                'id': t.course.id,
                'name': t.course.courses_name 
            })
            
    return JsonResponse({'courses': courses_data})

def get_subjects_by_exam_course(request):
    exam_id = request.GET.get('exam_id')
    course_id = request.GET.get('course_id')
    
    timetable_ids = ExamTimetable.objects.filter(exam_id=exam_id, course_id=course_id).values_list('id', flat=True)
    
    subjects_data = []
    if timetable_ids.exists():
        details = ExamTimetableDetail.objects.filter(exam_timetable_id__in=timetable_ids).select_related('subject')
        
        seen_subjects = set()
        for d in details:
            if d.subject and d.subject.id not in seen_subjects:
                seen_subjects.add(d.subject.id)
                subjects_data.append({
                    'id': d.subject.id,
                    'name': d.subject.subject_name 
                })
                
    return JsonResponse({'subjects': subjects_data})

def exam_result_create(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    exams = Exam.objects.all()
    context = {
        'exams': exams,
        'courses': None,
        'subjects': None,
        'students': None,
        'current_admin': current_admin,
    }

    if request.method == 'GET' and 'exam_type' in request.GET:
        exam_id = request.GET.get('exam_type')
        course_id = request.GET.get('course')
        subject_id = request.GET.get('subject')

        if exam_id and course_id and subject_id:
            context['courses'] = Course.objects.filter(id=course_id)
            context['subjects'] = Subject.objects.filter(id=subject_id)

            students = StudentEnrollment.objects.filter(course_id=course_id).select_related('student')
            context['students'] = students

    elif request.method == 'POST':
        exam_id = request.POST.get('selected_exam')
        course_id = request.POST.get('selected_course') 
        subject_id = request.POST.get('selected_subject')
        
        try:
            timetable_detail = ExamTimetableDetail.objects.get(
                exam_timetable__exam_id=exam_id,
                exam_timetable__course_id=course_id,
                subject_id=subject_id
            )
            timetable_detail_id = timetable_detail.id
        except ExamTimetableDetail.DoesNotExist:
            messages.error(request, "Exam Timetable Detail not found for the selected context!")
            return redirect('exam_result_create')

        for key, value in request.POST.items():
            if key.startswith('marks_'):
                student_id = key.replace('marks_', '')
                obtain_mark = value

                if obtain_mark:
                    ExamResult.objects.update_or_create(
                        timetable_detail_id=timetable_detail_id, 
                        student_id=student_id,
                        defaults={'obtain_mark': obtain_mark}
                    )
        
        messages.success(request, "All student marks have been successfully saved!")
        return redirect('exam_result_list')

    return render(request, 'admin/exam_results/exam_result_create.html', context)

def exam_result_edit(request, result_id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    result = get_object_or_404(ExamResult, id=result_id)
    
    if request.method == 'POST':
       obtain_mark = request.POST.get('obtain_mark')
        
       if obtain_mark:
           result.obtain_mark = obtain_mark
           result.save()
           messages.success(request, "Student mark updated successfully!")
           return redirect('exam_result_list')
       else:
           messages.error(request, "Obtain mark cannot be empty.")
    
    context = {
       'result': result,
       'current_admin': current_admin,
    }
    return render(request, 'admin/exam_results/exam_result_edit.html', context)

# fees CRUD 
def fees_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    invoices = Invoice.objects.all().order_by('-id')

    collected_data = Invoice.objects.filter(status='Paid').aggregate(total=Sum('amount'))
    total_collected = collected_data['total'] if collected_data['total'] else 0.00

    pending_data = Invoice.objects.filter(status='Pending').aggregate(total=Sum('amount'))
    total_pending = pending_data['total'] if pending_data['total'] else 0.00

    context = {
        'invoices': invoices,
        'total_collected': total_collected,
        'total_pending': total_pending,
        'current_admin': current_admin,
    }
    return render(request, 'admin/fees/fees_list.html', context)

def fees_create(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        student_id = request.POST.get('student_id')
        fee_description = request.POST.get('fee_description')
        amount = request.POST.get('amount')
        due_date = request.POST.get('due_date')
        status = request.POST.get('status')
        
        student_obj = Student.objects.get(student_id=student_id)
        
        enrollment = StudentEnrollment.objects.filter(student=student_obj).first()
        associated_course = enrollment.course if enrollment else None
        
        today_str = timezone.now().strftime('%Y%m%d')
        random_num = random.randint(100, 999)
        invoice_no = f"#INV-{today_str}-{random_num}"
        
        invoice = Invoice.objects.create(
            invoice_no=invoice_no,
            student=student_obj,
            course=associated_course, 
            fee_description=fee_description,
            amount=amount,
            due_date=due_date,
            status=status
        )
        
        if status == 'Paid':
            today_str = timezone.now().strftime('%Y%m%d')
            invoice.save()
            
        return redirect('fees_list')
        
    context = {
        'students': Student.objects.all().order_by('name'),
        'current_admin': current_admin,
    }
    return render(request, 'admin/fees/fees_create.html', context)

def fees_collect(request, invoice_no):
    invoice = get_object_or_404(Invoice, invoice_no=invoice_no)
    
    invoice.status = 'Paid'
    invoice.payment_date = timezone.now().date()
    invoice.save()
    
    return redirect('fees_list')

def delete_fees(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    invoice.delete()
    messages.success(request, 'Invoice deleted successfully.')
    return redirect('fees_list')

def edit_fees(request, invoice_id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    if request.method == "POST":
        student_id = request.POST.get('student_id')
        fee_description = request.POST.get('fee_description')
        amount = request.POST.get('amount')
        due_date = request.POST.get('due_date')
        status = request.POST.get('status')
        
        student_obj = Student.objects.get(student_id=student_id)
        
        enrollment = StudentEnrollment.objects.filter(student=student_obj).first()
        associated_course = enrollment.course if enrollment else None
        
        invoice.student = student_obj
        invoice.course = associated_course
        invoice.fee_description = fee_description
        invoice.amount = amount
        invoice.due_date = due_date
        invoice.status = status
        
        if status == 'Paid' and not invoice.payment_date:
            from django.utils import timezone
            invoice.payment_date = timezone.now().date()
            
        invoice.save()
        return redirect('fees_list')
        
    context = {
        'invoice': invoice,
        'students': Student.objects.all().order_by('name'),
        'current_admin': current_admin,
    }
    return render(request, 'admin/fees/fees_edit.html', context)

# user_info
# admin_info CRUD
def admin_info_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    admins = Admin.objects.all().order_by('-created_date')
    return render(request, 'admin/user_info/admin_info/admin_info_list.html', {'admins': admins, 'current_admin': current_admin,})

def create_admin_info(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        profile_pic = request.FILES.get('profile_pic') 

        try:
            Admin.objects.create(
                name=name,
                phone=phone,
                email=email,
                profile_pic=profile_pic 
            )
            messages.success(request, "Admin was created successfully")
            return redirect('admin_info_list')
        except Exception as e:
                messages.error(request, 'Error occurred while creating Admin: {e}')
    return render(request, 'admin/user_info/admin_info/create_admin_info.html', {'current_admin': current_admin,})

def admin_info_delete(request,admin_id):
    admin_info = get_object_or_404(Admin, admin_id=admin_id)
    admin_info.delete()
    messages.success(request, 'Admin_info deleted successfully.')
    return redirect('admin_info_list')

def admin_info_edit(request, id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    admin_member = get_object_or_404(Admin, id=id)

    if request.method == "POST":
        admin_member.name = request.POST.get('name')
        admin_member.phone = request.POST.get('phone')
        admin_member.email = request.POST.get('email')

        if request.FILES.get('profile_pic'):
            admin_member.profile_pic = request.FILES.get('profile_pic')

        admin_member.save()
        return redirect('admin_info_list') 

    context = {
        'admin_member': admin_member,
        'current_admin': current_admin,
    }
    return render(request, 'admin/user_info/admin_info/admin_info_edit.html', context)

# teacher_info CRUD 
def teacher_info_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    teachers = Teacher.objects.all().order_by('-created_date')
    return render(request, 'admin/user_info/teacher_info/teacher_info_list.html', {'teachers': teachers, 'current_admin': current_admin,})

def create_teacher(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        profile_pic = request.FILES.get('profile_pic') 

        try:
            Teacher.objects.create(
                name=name,
                phone=phone,
                email=email,
                profile_pic=profile_pic 
            )
            messages.success(request, "Teacher was created successfully")
            return redirect('teacher_info_list')
        except Exception as e:
                messages.error(request, 'Error occurred while creating teacher: {e}')
    return render(request, 'admin/user_info/teacher_info/create_teacher.html', {'current_admin': current_admin,})

def teacher_info_delete(request,teacher_id):
    teacher_info = get_object_or_404(Teacher, teacher_id=teacher_id)
    teacher_info.delete()
    messages.success(request, 'Teacher_info deleted successfully.')
    return redirect('teacher_info_list')
    
def teacher_info_edit(request, id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    teacher = get_object_or_404(Teacher, id=id)

    if request.method == "POST":
        teacher.name = request.POST.get('name')
        teacher.phone = request.POST.get('phone')
        teacher.email = request.POST.get('email')

        if request.FILES.get('profile_pic'):
            teacher.profile_pic = request.FILES.get('profile_pic')

        teacher.save()
        return redirect('teacher_info_list') 

    context = {
        'teacher': teacher,
        'current_admin': current_admin,
    }
    return render(request, 'admin/user_info/teacher_info/teacher_info_edit.html', context)

# student_info CRUD 
def student_info_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    students = Student.objects.all().order_by('-created_date')
    return render(request, 'admin/user_info/student_info/student_info_list.html', {'students': students, 'current_admin': current_admin,})

def create_student_info(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        name = request.POST.get('name')
        birth_date = request.POST.get('birth_date')
        gender = request.POST.get('gender')
        parent_name = request.POST.get('parent_name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        address = request.POST.get('address')
        profile_pic = request.FILES.get('profile_pic')

        try:
            Student.objects.create(
                name=name,
                profile_pic=profile_pic,
                birth_date=birth_date,
                gender=gender,
                parent_name=parent_name,
                phone=phone,
                email=email,
                address=address
            )
            messages.success(request, f"Student {name} created successfully.")
            return redirect('student_info_list')

        except Exception as e:
            messages.error(request, f"Error occurred: {e}")
    return render(request, 'admin/user_info/student_info/create_student_info.html', {'current_admin': current_admin,})

def student_info_delete(request, student_id):
    student_info = get_object_or_404(Student, student_id=student_id)
    student_info.delete()
    messages.success(request, 'Student_info deleted successfully.')
    return redirect('student_info_list')

def student_info_edit(request, id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    student = get_object_or_404(Student, id=id)

    if request.method == "POST":
        student.name = request.POST.get('name')
        student.birth_date = request.POST.get('birth_date')
        student.gender = request.POST.get('gender')
        student.parent_name = request.POST.get('parent_name')
        student.phone = request.POST.get('phone')
        student.email = request.POST.get('email')
        student.address = request.POST.get('address')

        if request.FILES.get('profile_pic'):
            student.profile_pic = request.FILES.get('profile_pic')

        student.save()
        return redirect('student_info_list') 

    context = {
        'student': student,
        'current_admin': current_admin,
    }
    return render(request, 'admin/user_info/student_info/student_info_edit.html', context)

#Account
def account_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    accounts = Account.objects.all().select_related('admin', 'teacher', 'student').order_by('-created_date')
    
    context = {
        'accounts': accounts,
        'current_admin': current_admin,
    }
    return render(request, 'admin/user_info/account/account_lists.html', context)

def create_account(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    if request.method == "POST":
        user_type = request.POST.get('user_type') 
        user_id = request.POST.get('user_id')
        password = request.POST.get('password')

        try:
            new_account = Account(password=password, role=user_type)

            if user_type == 'admin':
                new_account.admin = Admin.objects.get(admin_id=user_id)
            elif user_type == 'teacher':
                new_account.teacher = Teacher.objects.get(teacher_id=user_id)
            elif user_type == 'student':
                new_account.student = Student.objects.get(student_id=user_id)

            new_account.save()
            messages.success(request, f"ID: {user_id} for {user_type} account created successfully.")
            return redirect('account_list')

        except Exception as e:
            messages.error(request, f"Error: {e}")

    allocated_admins = Account.objects.filter(admin__isnull=False).values_list('admin_id', flat=True)
    allocated_teachers = Account.objects.filter(teacher__isnull=False).values_list('teacher_id', flat=True)
    allocated_students = Account.objects.filter(student__isnull=False).values_list('student_id', flat=True)

    # Account Exclude
    available_admins = Admin.objects.exclude(admin_id__in=allocated_admins)
    available_teachers = Teacher.objects.exclude(teacher_id__in=allocated_teachers)
    available_students = Student.objects.exclude(student_id__in=allocated_students)

    context = {
        'available_admins': available_admins,
        'available_teachers': available_teachers,
        'available_students': available_students,
        'current_admin': current_admin,
    }
    return render(request, 'admin/user_info/account/create_account.html', context)

def delete_account(request, account_id):
    account = get_object_or_404(Account, id=account_id)
    account.delete()
    messages.success(request, 'Account deleted successfully.')
    return redirect('account_list')

def change_password(request, account_id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'admin':
        return redirect('login')
    
    current_admin = Admin.objects.filter(admin_id=user_id).first()
    
    account = get_object_or_404(Account, id=account_id)

    if request.method == "POST":
        new_pass = request.POST.get('new_password')
        
        account.password = new_pass
        account.save()
        
        messages.success(request, "Password changed successfully for account ID: {}".format(account_id))
        return redirect('account_list')

    context = {
        'account': account,
        'current_admin': current_admin,
    }
    return render(request, 'admin/user_info/account/change_password.html', context)

# student 
def my_info(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'student':
        return redirect('login')
    
    student = Student.objects.filter(student_id=user_id).first()
    
    fee_payments = Invoice.objects.filter(student=student)
    
    attendance_records = AttendanceLog.objects.filter(student=student)
    total_days = attendance_records.count()
    present_days = attendance_records.filter(status='Present').count()
    absent_days = attendance_records.filter(status='Absent').count()
    
    attendance_percentage = int((present_days / total_days) * 100) if total_days > 0 else 0
    exams = Exam.objects.all()
    selected_exam_id = request.GET.get('exam')
    if not selected_exam_id and exams.exists():
        selected_exam_id = exams.first().id
    exam_results = ExamResult.objects.filter(
        student=student,
        timetable_detail__exam_timetable__exam_id=selected_exam_id
    ).select_related(
        'timetable_detail__subject',
        'timetable_detail__exam_timetable__exam'
    ).order_by('-created_date')
    context = {
        'student': student,
        'fee_payments': fee_payments,
        'attendance_percentage': attendance_percentage,
        'present_days': present_days,
        'absent_days': absent_days,
        'exam_results': exam_results,  
        'exams': exams,
        'selected_exam_id': int(selected_exam_id) if selected_exam_id else None,
    }
    return render(request, "student/my_info.html", context)

def student_profile(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'student':
        return redirect('login')
    
    try:
        student = Student.objects.filter(student_id=user_id).first()
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect('student_dashboard')

    if request.method == "POST":
        student.name = request.POST.get('name')
        student.birth_date = request.POST.get('birth_date')
        student.gender = request.POST.get('gender')
        student.parent_name = request.POST.get('parent_name')
        student.phone = request.POST.get('phone')
        student.address = request.POST.get('address')

        if request.FILES.get('profile_pic'):
            student.profile_pic = request.FILES.get('profile_pic')

        student.save()
        messages.success(request, "Your profile has been updated successfully!")
        return redirect('my_info')

    context = {
        'student': student
    }
    return render(request, 'student/student_profile.html', context)

def my_attendance(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')

    if not user_id or role != 'student':
        return redirect('login')

    student = Student.objects.filter(student_id=user_id).first()
    
    attendance_records = AttendanceLog.objects.filter(student=student).select_related('attendance').order_by('-attendance__date')
    
    total_days = attendance_records.count()
    present_days = attendance_records.filter(status='Present').count()
    absent_days = attendance_records.filter(status='Absent').count()

    attendance_percentage = int((present_days / total_days) * 100) if total_days > 0 else 0

    context = {
        'student': student,
        'attendance_records': attendance_records, 
        'attendance_percentage': attendance_percentage,
        'present_days': present_days,
        'absent_days': absent_days,
    }
    return render(request, "student/my_attendance.html", context)

def my_result(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'student':
        return redirect('login')
    
    student = Student.objects.filter(student_id=user_id).first()
    enrollment = StudentEnrollment.objects.filter(student=student).select_related('course').first()
    current_batch = enrollment.course.courses_name if enrollment and enrollment.course else "N/A" 
           
    results = ExamResult.objects.filter(student=student).select_related(
        'student',
        'timetable_detail__subject',
        'timetable_detail__exam_timetable',
    ).all()
        
    total_full_marks = sum(r.timetable_detail.full_mark for r in results if r.timetable_detail)
    total_passing_marks = sum(r.timetable_detail.pass_mark for r in results if r.timetable_detail)
    total_obtained_marks = sum(r.obtain_mark for r in results)
    
    percentage = (total_obtained_marks / total_full_marks * 100) if total_full_marks > 0 else 0

    if percentage >= 90:
        overall_grade = "A+ Average"
    elif percentage >= 80:
        overall_grade = "B+ Average"
    elif percentage >= 70:
        overall_grade = "B Average"
    elif percentage >= 60:
        overall_grade = "C Average"
    elif percentage >= 50:
        overall_grade = "D Average"
    else:
        overall_grade = "F (Fail)"

    total_exams = results.values('timetable_detail__exam_timetable').distinct().count()
    total_exams_str = f"{total_exams} Sessions" if total_exams > 0 else "0 Sessions"

    rank_in_class = "N/A"
    
    if enrollment and enrollment.course and student:
        same_batch_enrollments = StudentEnrollment.objects.filter(course=enrollment.course).select_related('student')
        total_students_in_class = same_batch_enrollments.count()
        
        student_ranks = []
        for enroll in same_batch_enrollments:
            s_results = ExamResult.objects.filter(student=enroll.student)
            s_total = sum(r.obtain_mark for r in s_results)
            
            student_ranks.append({
                'student_db_id': enroll.student.id, 
                'total_mark': s_total
            })
        
        student_ranks = sorted(student_ranks, key=lambda x: x['total_mark'], reverse=True)
        
        rank_number = 1
        for index, item in enumerate(student_ranks):
            if item['student_db_id'] == student.id: 
                rank_number = index + 1
                break
                
        rank_in_class = f"#{rank_number:02d} / {total_students_in_class}"

    context = {
        'student': student,
        'results': results,
        'total_full_marks': total_full_marks,
        'total_passing_marks': total_passing_marks,
        'total_obtained_marks': total_obtained_marks,
        'percentage': round(percentage, 1), 
        
        'current_batch': current_batch,
        'overall_grade': overall_grade,
        'total_exams_str': total_exams_str,
        'rank_in_class': rank_in_class,
    }
    return render(request, "student/my_result.html", context)

def my_fees(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'student':
        return redirect('login')
    
    student = Student.objects.filter(student_id=user_id).first()
    fee_payments = Invoice.objects.filter(student=student)
    totals = fee_payments.aggregate(
        total_fee=Sum('amount'),
        paid_fee=Sum('amount', filter=Q(status='Paid')),
        pending_fee=Sum('amount', filter=Q(status='Pending'))
    )

    total_course_fee = totals['total_fee'] or 0.00
    total_paid = totals['paid_fee'] or 0.00
    remaining_balance = totals['pending_fee'] or 0.00
    context = {
        'student': student,
        'fee_payments': fee_payments,
        'total_course_fee': total_course_fee,
        'total_paid': total_paid,
        'remaining_balance': remaining_balance,
    }
    return render(request, "student/my_fees.html", context)

#teacher
# teacher information 
def tch_info(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'teacher':
        return redirect('login')
    
    try:
        teacher = Teacher.objects.get(teacher_id=user_id)
        assignments = TeacherAssignment.objects.filter(teacher_id=user_id).select_related('subject')
        total_students = Student.objects.count() if 'Student' in globals() else 450
        total_teacher = Teacher.objects.count()
        
    except Teacher.DoesNotExist:
        teacher = None
        assignments = []
        total_students = 0

    context = {
        'teacher': teacher,
        'assignments': assignments,
        'total_students': total_students,
        'total_teacher' : total_teacher
    }
    
    return render(request, "teacher/teacher_info/tch_info.html", context)

def tch_profile_edit(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'teacher':
        return redirect('login')
        
    try:
        teacher = Teacher.objects.get(teacher_id=user_id)
        
        if request.method == "POST":
            teacher.name = request.POST.get('name')
            teacher.phone = request.POST.get('phone')
            
            if request.FILES.get('profile_pic'):
                teacher.profile_pic = request.FILES.get('profile_pic')
                
            teacher.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('tch_info') 
            
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect('login')

    context = {
        'teacher': teacher,
    }
    return render(request, 'teacher/teacher_info/tch_profile_edit.html', context)

# attendance CRUD 
def tch_attendance_list(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'teacher':
        return redirect('login')
    
    teacher = Teacher.objects.get(teacher_id=user_id)
    
    selected_course = request.GET.get('course')
    selected_date = request.GET.get('date')

    attendances = Attendance.objects.all().order_by('-date')
    courses = Course.objects.all()

    if selected_course:
        attendances = attendances.filter(course_id=selected_course)

    if selected_date:
        attendances = attendances.filter(date=selected_date)

    context = {
        'teacher': teacher,
        'attendances': attendances,
        'courses': courses,
    }
    return render(request, 'teacher/attendance/attendance_list.html', context)

def tch_attendance_create(request):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'teacher':
        return redirect('login')
    
    teacher = Teacher.objects.get(teacher_id=user_id)
    
    courses = Course.objects.all()
    students = None
    selected_course = None
    today = timezone.localdate()  

    if request.method == "POST":
        action = request.POST.get('action')
        course_id = request.POST.get('course_id')
        
        if course_id:
            try:
                selected_course = Course.objects.get(id=course_id)
            except Course.DoesNotExist:
                messages.error(request, "not found courses")
                return redirect('take_attendance')

        if action == "load_students" and selected_course:
            enrollments = StudentEnrollment.objects.filter(course=selected_course).select_related('student')
            students = [enro.student for enro in enrollments]

        elif action == "save_attendance" and selected_course:
            if Attendance.objects.filter(course=selected_course, date=today).exists():
                messages.error(request, f"Attendance has already been taken for {selected_course.courses_name} on ({today})")
                return redirect('attendance_list')

            attendance_master = Attendance.objects.create(
                course=selected_course,
                date=today
            )

            enrollments = StudentEnrollment.objects.filter(course=selected_course)
            
            for enro in enrollments:
                status_val = request.POST.get(f'status_{enro.student.id}', 'Present') 
                
                AttendanceLog.objects.create(
                    attendance=attendance_master,
                    student=enro.student,
                    status=status_val
                )

            messages.success(request, f"{selected_course.courses_name} take Attendance successfully")
            return redirect('tch_attendance_list')

    context = {
        'courses': courses,
        'students': students,
        'selected_course': selected_course,
        'teacher': teacher,
    }
    return render(request, 'teacher/attendance/attendance_create.html', context)

def tch_attendance_details(request, attendance_id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    
    if not user_id or role != 'teacher':
        return redirect('login')
    
    teacher = Teacher.objects.get(teacher_id=user_id)
    
    attendance = get_object_or_404(Attendance, id=attendance_id)
    logs = AttendanceLog.objects.filter(attendance=attendance).select_related('student')
    
    if request.method == "POST":
        for log in logs:
            posted_status = request.POST.get(f'status_{log.id}')
            
            if posted_status and posted_status != log.status:
                log.status = posted_status
                log.save()
        
        messages.success(request, "Attendance log updated successfully!")
        
        return redirect('tch_attendance_details', attendance_id=attendance.id)

    present_count = logs.filter(status='Present').count()
    absent_count = logs.filter(status='Absent').count()

    context = {
        'attendance': attendance,
        'logs': logs,
        'present_count': present_count,
        'absent_count': absent_count,
        'teacher': teacher,
    }    
    return render(request, 'teacher/attendance/attendance_details.html', context)

def tch_attendance_delete(request, attendance_id):
    attendance = get_object_or_404(Attendance, id=attendance_id)
    attendance.delete()
    messages.success(request, 'Attendance record deleted successfully.')
    return redirect('tch_attendance_list')

# logout_view
def logout_view(request):
    request.session.flush()
    return redirect('login')