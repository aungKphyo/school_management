from django.urls import path
from . import views

urlpatterns = [
    # login and register
        # login
        path('', views.login, name="login"),
        
        # register
        path('register/', views.register, name="register"),
    
    # admin start
        # dashboard CRUD
        path('admin/', views.dashboard, name='admin_dashboard'),
        
        # student enrollment CRUD
        path('admin/stu_enrollment/', views.stu_enroll_list, name='stu_enroll_list'),
        path('admin/stu_enrollment/create/', views.stu_enroll_create, name='stu_enroll_create'),
        path('admin/stu_enrollment/stu_details/<int:pk>/', views.stu_enroll_detail, name='stu_enroll_detail'),
        path('admin/stu_enrollment/delete/<int:pk>/', views.delete_stu_enroll, name='delete_stu_enroll'),
        path('admin/stu_enrollment/edit/<int:pk>/', views.edit_stu_enro, name='edit_stu_enro'),
        
        # teacher_assignments CRUD
        path('admin/teacher_assi/', views.teacher_assi_list, name='teacher_assi_list'),
        path('admin/teacher_assi/create/', views.teacher_assi_create, name='teacher_assi_create'),
        path('admin/teacher_assi/edit/<int:pk>/', views.edit_assi_teacher, name='edit_assi_teacher'),
        path('admin/teacher_assi/delete/<int:pk>/', views.delete_assi_teacher, name='delete_assi_teacher'),
        
        # courses CRUD
        path('admin/courses/', views.courses_list, name='courses_list'),
        path('admin/courses/create/', views.courses_create, name='courses_create'),
        path('admin/courses/edit/<int:id>/', views.courses_edit, name='courses_edit'),
        path('admin/courses/delete/<int:id>/', views.courses_delete, name='courses_delete'),
        
        # subjects CRUD
        path('admin/subjects/', views.subjects_list, name='subjects_list'),
        path('admin/subjects/create/', views.subjects_create, name='subjects_create'),
        path('admin/subjects/edit/<int:id>/', views.subjects_edit, name='subjects_edit'),
        path('admin/subjects/delete/<int:id>/', views.subjects_delete, name='subjects_delete'),
        
        # attendance CRUD 
        path('admin/attendances/', views.attendance_list, name='attendance_list'),
        path('admin/attendances/create', views.attendance_create, name='attendance_create'),
        path('admin/attendances/details/<int:attendance_id>/', views.attendance_details, name='attendance_details'),
        path('admin/attendances/delete/<int:attendance_id>/', views.attendance_delete, name='attendance_delete'),
        # exam CRUD
        path('admin/exams/', views.exams_list, name='exams_list'),
        path('admin/exams/create/', views.exams_create, name='exams_create'),
        path('admin/exams/edit/<int:exam_id>/', views.exams_edit, name='exams_edit'),
        path('admin/exams/delete/<int:exam_id>/', views.exams_delete, name='exams_delete'),
        
        # exams_timetable CRUD
        path('ajax/load-subjects/', views.load_subjects, name='ajax_load_subjects'),
        path('admin/exams_timetable/', views.exams_timetable_list, name='exams_timetable_list'),
        path('admin/exams_timetable/create/', views.exams_timetable_create, name='create_exam_timetable'),
        path('admin/exams_timetable/edit/<int:detail_id>/', views.exams_timetable_edit, name='edit_exam_timetable'),
        
        # exam_result CRUD
        path('admin/exam_result/', views.exam_result_list, name='exam_result_list'),
        path('admin/exam_result/create/', views.exam_result_create, name='exam_result_create'),
        path('admin/exam_result/edit/<int:result_id>/', views.exam_result_edit, name='edit_exam_result'),
        
        # 🚨 JavaScript Fetch က ခေါ်ယူမည့် API လမ်းကြောင်းများ
        path('admin/exam_result/get-courses/', views.get_courses_by_exam, name='get_courses_by_exam'),
        path('admin/exam_result/get-subjects/', views.get_subjects_by_exam_course, name='get_subjects_by_exam_course'),
        
        # fees CRUD 
        path('admin/fees/', views.fees_list, name='fees_list'),
        path('admin/fees/create/', views.fees_create, name='fees_create'),
        path('admin/fees/collect/<str:invoice_no>/', views.fees_collect, name='fees_collect'),
        path('admin/fees/edit/<int:invoice_id>/', views.edit_fees, name='edit_fees'),
        path('admin/fees/delete/<int:invoice_id>/', views.delete_fees, name='delete_fees'),
        
        
        # user_info
            # admin_info
            path('admin/admin_info/', views.admin_info_list, name="admin_info_list"),
            path('admin/admin_info/create/', views.create_admin_info, name="create_admin_info"),
            path('admin/admin_info/delete/<str:admin_id>/', views.admin_info_delete, name="admin_info_delete"),
            path('admin/admin_info/edit/<int:id>/', views.admin_info_edit, name='admin_info_edit'),
           
            # teacher_info 
            path('admin/teacher_info/', views.teacher_info_list, name="teacher_info_list"),
            path('admin/teacher_info/create/', views.create_teacher, name="create_teacher"),
            path('admin/teacher_info/delete/<str:teacher_id>/', views.teacher_info_delete, name="teacher_info_delete"),
            path('admin/teacher_info/edit/<int:id>/', views.teacher_info_edit, name='teacher_info_edit'),
             
            # student_info
            path('admin/student_info/', views.student_info_list, name="student_info_list"),
            path('admin/student_info/create/', views.create_student_info, name="create_student_info"),
            path('admin/student_info/delete/<str:student_id>/', views.student_info_delete, name="student_info_delete"),
            path('admin/student_info/edit/<int:id>/', views.student_info_edit, name='student_info_edit'),

            #Account
            path('admin/account/', views.account_list, name="account_list"),
            path('admin/account/create/', views.create_account, name="create_account"),
            path('admin/account/delete/<int:account_id>/', views.delete_account, name="delete_account"),
            path('admin/account/change_password/<int:account_id>/', views.change_password, name="change_password"),
    # admin close
    
    # student start
        # student info
        path('student/', views.my_info, name='my_info'),
        path('student/profile/', views.student_profile, name='student_profile'),
        
        # student attendance
        path('student/my_attendance/', views.my_attendance, name='my_attendance'),
        
        # student result
        path('student/my_result/', views.my_result, name='my_result'),
        
        # student fees 
        path('student/my_fees/', views.my_fees, name='my_fees'),
    # student end
    
    # teacher start 
        # teacher info
        path('teacher/', views.tch_info, name='tch_info'),
        path('teacher/profile/edit/', views.tch_profile_edit, name='tch_profile_edit'),
        
        # attendance CRUD FOR teacher 
        path('teacher/attendance/', views.tch_attendance_list, name='tch_attendance_list'),
        path('teacher/attendance/create', views.tch_attendance_create, name='tch_attendance_create'),
        path('teacher/attendance/details/<int:attendance_id>/', views.tch_attendance_details, name='tch_attendance_details'),
        path('admin/attendances/delete/<int:attendance_id>/', views.tch_attendance_delete, name='tch_attendance_delete'),
    # teacher end 
        
    # logout
    path('logout/', views.logout_view, name='logout'),
]