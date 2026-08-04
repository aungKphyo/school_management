from django.db import models
from django.utils import timezone
from django.db.models import Sum

# Create your models here.

class Admin(models.Model):
    admin_id = models.CharField(max_length=20, unique=True, editable=False)
    profile_pic = models.ImageField(upload_to='admin/', blank=True, null=True) 
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(unique=True)
    created_date = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.admin_id:
            current_year = timezone.now().year
            prefix = f"ADM-{current_year}-"

            last_admin = Admin.objects.filter(admin_id__startswith=prefix).order_by('-admin_id').first()

            if last_admin:
                last_number = int(last_admin.admin_id.split('-')[-1])
                new_number = last_number + 1
            else:
                new_number = 1

            self.admin_id = f"{prefix}{new_number:04d}"

        super(Admin, self).save(*args, **kwargs)

    def __str__(self):
        return f"{self.admin_id} - {self.name}"

class Teacher(models.Model):
    teacher_id = models.CharField(max_length=20, unique=True, editable=False)
    profile_pic = models.ImageField(upload_to='teachers/', blank=True, null=True) 
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(unique=True)
    created_date = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.teacher_id:
            current_year = timezone.now().year 
            prefix = f"TCH-{current_year}-"

            last_teacher = Teacher.objects.filter(teacher_id__startswith=prefix).order_by('-teacher_id').first()

            if last_teacher:
                last_number = int(last_teacher.teacher_id.split('-')[-1])
                new_number = last_number + 1
            else:
                new_number = 1

            self.teacher_id = f"{prefix}{new_number:04d}"

        super(Teacher, self).save(*args, **kwargs)

    def __str__(self):
        return f"{self.teacher_id} - {self.name}"
    
class Student(models.Model):
    student_id = models.CharField(max_length=20, unique=True, editable=False)
    profile_pic = models.ImageField(upload_to='students/', blank=True, null=True)
    name = models.CharField(max_length=100)
    birth_date = models.DateField()
    gender = models.CharField(max_length=10)
    parent_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(unique=True)
    address = models.TextField()
    created_date = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.student_id:
            current_year = timezone.now().year 
            prefix = f"STU-{current_year}-"

            last_student = Student.objects.filter(student_id__startswith=prefix).order_by('-student_id').first()

            if last_student:
                last_number = int(last_student.student_id.split('-')[-1])
                new_number = last_number + 1
            else:
                new_number = 1

            self.student_id = f"{prefix}{new_number:04d}"

        super(Student, self).save(*args, **kwargs)

    def __str__(self):
        return f"{self.student_id} - {self.name}"
  
class Account(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('teacher', 'Teacher'),
        ('student', 'Student'),
    ]

    admin = models.ForeignKey(Admin, to_field='admin_id', on_delete=models.CASCADE, blank=True, null=True)
    teacher = models.ForeignKey(Teacher, to_field='teacher_id', on_delete=models.CASCADE, blank=True, null=True)
    student = models.ForeignKey(Student, to_field='student_id', on_delete=models.CASCADE, blank=True, null=True)
    
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    created_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.admin:
            return f"{self.admin.admin_id} ({self.role})"
        elif self.teacher:
            return f"{self.teacher.teacher_id} ({self.role})"
        elif self.student:
            return f"{self.student.student_id} ({self.role})"
        return f"Unknown Account ({self.role})"
    
class Subject(models.Model):
    subject_name = models.CharField(max_length=100)
    created_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.subject_name

class Course(models.Model):
    courses_name = models.CharField(max_length=150)
    created_date = models.DateTimeField(auto_now_add=True) 

    def __str__(self):
        return self.courses_name
    
class CourseDetails(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, db_column='sub_id')

    class Meta:
        db_table = 'school_app_courses_details'
        
class TeacherAssignment(models.Model):
    teacher = models.ForeignKey(Teacher, to_field='teacher_id', on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    assigned_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.teacher.name} -> {self.subject.subject_name}"
    
class StudentEnrollment(models.Model):
    student = models.ForeignKey(Student, to_field='student_id', on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    created_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course') 

    def __str__(self):
        return f"{self.student.student_id} - {self.course.courses_name}"
    
class Attendance(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="attendances")
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('course', 'date')

    def __str__(self):
        return f"{self.course.courses_name} - {self.date}"

    @property
    def total_students(self):
        return self.logs.count()

    @property
    def present_count(self):
        return self.logs.filter(status='Present').count()

    @property
    def absent_count(self):
        return self.logs.filter(status='Absent').count()

    @property
    def attendance_rate(self):
        total = self.total_students
        if total == 0:
            return 0
        return round((self.present_count / total) * 100)

class AttendanceLog(models.Model):
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
    ]
    
    attendance = models.ForeignKey(Attendance, on_delete=models.CASCADE, related_name="logs")
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    class Meta:
        unique_together = ('attendance', 'student')

    def __str__(self):
        return f"{self.student.name} - {self.status} ({self.attendance.date})"
    
class Invoice(models.Model):
    STATUS_CHOICES = [
        ('Paid', 'Paid'),
        ('Pending', 'Pending'),
    ]

    invoice_no = models.CharField(max_length=50, unique=True, verbose_name="Invoice ID")
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="invoices")
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    
    fee_description = models.CharField(max_length=255, verbose_name="Fee Description") 
    amount = models.DecimalField(max_digits=10, decimal_places=2) 
    
    due_date = models.DateField(verbose_name="Due Date")
    payment_date = models.DateField(null=True, blank=True, verbose_name="Payment Date")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.invoice_no} - {self.student.name} ({self.status})"

    class Meta:
        ordering = ['-due_date']

class StudentFeeSummary(models.Model):
    student = models.OneToOneField(Student, on_delete=models.CASCADE, related_name="fee_summary")
    total_course_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Fee Summary for {self.student.name}"

    @property
    def total_paid(self):
        paid_sum = self.student.invoices.filter(status='Paid').aggregate(Sum('amount'))['amount__sum']
        return paid_sum if paid_sum else 0.00

    @property
    def remaining_balance(self):
        return self.total_course_fee - self.total_paid
    
class Exam(models.Model):
    exam_name = models.CharField(max_length=150, unique=True)
    created_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.exam_name
    
class ExamTimetable(models.Model):
    exam = models.ForeignKey('Exam', on_delete=models.CASCADE) 
    course = models.ForeignKey('Course', on_delete=models.CASCADE)
    created_date = models.DateTimeField(auto_now_add=True) 

    def __str__(self):
        return f"{self.exam} - {self.course}"

class ExamTimetableDetail(models.Model):
    exam_timetable = models.ForeignKey(ExamTimetable, on_delete=models.CASCADE, related_name='details')
    subject = models.ForeignKey('Subject', on_delete=models.CASCADE)
    full_mark = models.IntegerField(default=200)
    pass_mark = models.IntegerField(default=145)
    date = models.DateField()
    start_time = models.TimeField()  
    end_time = models.TimeField()
    created_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject.subject_name} ({self.date})"
    
class ExamResult(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    timetable_detail = models.ForeignKey(ExamTimetableDetail, on_delete=models.CASCADE)
    obtain_mark = models.PositiveIntegerField()
    created_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('student', 'timetable_detail')

    @property
    def get_grade(self):
        full_mark = self.timetable_detail.full_mark 
        pass_mark = self.timetable_detail.pass_mark 
        obtain = self.obtain_mark                  

        if obtain < pass_mark:
            return 'F'
            
        total_range = full_mark - pass_mark 
        student_range = obtain - pass_mark  
        
        percentage = (student_range / total_range) * 100 if total_range > 0 else 0
        
        if percentage >= 75: return 'A'
        elif percentage >= 40: return 'B'
        else: return 'C'