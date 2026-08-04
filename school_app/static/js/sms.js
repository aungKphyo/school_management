// Mobile Toggle Function for responsive sidebar control
function toggleSidebar() {
    document.getElementById('sidebarMenu').classList.toggle('show');
}

// for class subject teacher filter
// Dependent Dropdown Filtering Logic
document.addEventListener("DOMContentLoaded", function () {
    const subjectSelect = document.getElementById("subjectSelect");
    const teacherSelect = document.getElementById("teacherSelect");

    subjectSelect.addEventListener("change", function () {
        const selectedSubjectId = this.value;

        teacherSelect.innerHTML = '<option value="" selected disabled>🔄 Loading teachers...</option>';
        teacherSelect.disabled = true;

        if (selectedSubjectId) {
            fetch(`/api/get-teachers-by-subject/?subject_id=${selectedSubjectId}`)
                .then(response => {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.json();
                })
                .then(teachers => {
                    teacherSelect.innerHTML = '<option value="" selected disabled>Choose Teacher...</option>';
                            
                    if (teachers.length === 0) {
                        teacherSelect.innerHTML = '<option value="" selected disabled> No teachers assigned for this subject</option>';
                    } else {
                        teachers.forEach(teacher => {
                            const option = document.createElement("option");
                            option.value = teacher.tec_id; 
                            option.textContent = teacher.name; 
                            teacherSelect.appendChild(option);
                        });
                        teacherSelect.disabled = false;
                    }
                })
                .catch(error => {
                    console.error("Error fetching teachers:", error);
                    teacherSelect.innerHTML = '<option value="" selected disabled>⚠️ Error loading teachers!</option>';
                });
        }
    });
});


// Student details modal data fetch function
// student attendance log edit mode toggle function
function toggleEditMode() {
    // Get Buttons
    const editBtn = document.getElementById('editLogBtn');
    const saveBtn = document.getElementById('saveLogBtn');
    const cancelBtn = document.getElementById('cancelLogBtn');
            
    // Get Containers
    const viewContainers = document.querySelectorAll('.view-status-container');
    const editContainers = document.querySelectorAll('.edit-status-container');
            
    // Toggle Top Buttons
    editBtn.classList.toggle('d-none');
    saveBtn.classList.toggle('d-none');
    cancelBtn.classList.toggle('d-none');
            
    // Toggle Status Inputs inside Table
    viewContainers.forEach(el => el.classList.toggle('d-none'));
    editContainers.forEach(el => {
        el.classList.toggle('d-none');
        el.classList.toggle('d-flex'); 
    });
}

// for exam timetable create
        document.getElementById('courseSelect').addEventListener('change', function() {
            const courseId = this.value;
            const container = document.getElementById('subjectsContainer');
            const placeholder = document.getElementById('placeholderText');
            const actions = document.getElementById('formActions');
            
            container.innerHTML = '';
            
            if (courseId) {
                fetch(`/ajax/load-subjects/?course_id=${courseId}`)
                    .then(response => response.json())
                    .then(data => {
                        if(data.length === 0) {
                            container.innerHTML = '<div class="col-12 text-center text-danger py-4">No subjects found for this course!</div>';
                            actions.classList.add('none');
                            return;
                        }

                        actions.classList.remove('d-none');

                        data.forEach((subject, index) => {
                            const cardHTML = `
                                <div class="col-md-6">
                                    <div class="card border-0 shadow-sm bg-white h-100">
                                        <!-- Card Header (Subject Name) -->
                                        <div class="card-header bg-light border-0 py-3 d-flex justify-content-between align-items-center">
                                            <h5 class="fw-bold m-0 text-primary">${subject.subject_name}</h5>
                                            <span class="badge bg-secondary">Subject #${index + 1}</span>
                                            <input type="hidden" name="subject_ids[]" value="${subject.id}">
                                        </div>
                                        
                                        <!-- Card Body (to add values Form Inputs) -->
                                        <div class="card-body p-4">
                                            <div class="row g-3">
                                                <div class="col-6">
                                                    <label class="form-label small fw-bold text-secondary">Full-Mark</label>
                                                    <input type="number" class="form-control" name="full_marks[]" value="200" required>
                                                </div>
                                                <div class="col-6">
                                                    <label class="form-label small fw-bold text-secondary">Pass-Mark</label>
                                                    <input type="number" class="form-control" name="pass_marks[]" value="145" required>
                                                </div>
                                                <div class="col-12">
                                                    <label class="form-label small fw-bold text-secondary">Exam Date</label>
                                                    <input type="date" class="form-control" name="dates[]" required>
                                                </div>
                                                <div class="col-6">
                                                    <label class="form-label small fw-bold text-secondary">Start Time</label>
                                                    <input type="time" class="form-control" name="start_times[]" value="09:00" required>
                                                </div>
                                                <div class="col-6">
                                                    <label class="form-label small fw-bold text-secondary">End Time</label>
                                                    <input type="time" class="form-control" name="end_times[]" value="11:00" required>
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            `;
                            container.insertAdjacentHTML('beforeend', cardHTML);
                        });
                    })
                    .catch(error => console.error('Error:', error));
            } else {
                container.appendChild(placeholder);
                actions.classList.add('d-none');
            }
        });  

// view password for admin
function togglePassword(loopId) {
    const passwordElement = document.getElementById(`pass-${loopId}`);
    const iconElement = document.getElementById(`icon-${loopId}`);
    const realPassword = passwordElement.getAttribute('data-password');

    if (passwordElement.innerText === '••••••••') {
        passwordElement.innerText = realPassword;
        iconElement.classList.remove('bi-eye-slash');
        iconElement.classList.add('bi-eye');
    } else {
        passwordElement.innerText = '••••••••';
        iconElement.classList.remove('bi-eye');
        iconElement.classList.add('bi-eye-slash');
    }
}