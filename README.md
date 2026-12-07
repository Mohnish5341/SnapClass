<div align="center">

# 📸 SnapClass

*AI-Powered Classroom Attendance System using Facial Recognition and Speaker Embeddings*

</div>

---

## Application Preview

https://github.com/user-attachments/assets/5fc3f2f6-d202-49c1-b5f0-e1b75f22842a

| Home | Login |
| :---: | :---: |
| <img src="assets/Home.png" alt="Home Page" width="420" /> | <img src="assets/login.png" alt="Login Page" width="420" /> |

| Student Login | Enroll Course |
| :---: | :---: |
| <img src="assets/StudentLogin.png" alt="Student Login Page" width="420" /> | <img src="assets/EnrollCourse.png" alt="Enroll Course Page" width="420" /> |

| Teacher Register | Manage Course |
| :---: | :---: |
| <img src="assets/TeacherRegister.png" alt="Teacher Register Page" width="420" /> | <img src="assets/ManageCourse.png" alt="Manage Course Page" width="420" /> |

| Take Attendance | Attendance Record |
| :---: | :---: |
| <img src="assets/TakeAttendance.png" alt="Take Attendance Page" width="420" /> | <img src="assets/AttendanceRecord.png" alt="Attendance Record Page" width="420" /> |
---

## Overview

This project implements **SnapClass**, an AI-powered attendance and course management platform for classrooms.

Teachers and students can interact with the application through distinct portals to enroll in subjects, share join links and QR codes, and record attendance using facial recognition or voice biometrics.

Student biometric profiles (128-dimensional face embeddings and optional 256-dimensional voice embeddings), teacher credentials, subjects, enrollments, and attendance logs are stored in Supabase.

During attendance sessions, SnapClass processes classroom photos or recorded audio, matches detected faces or speech segments against enrolled students, displays a review table for teacher confirmation, and saves attendance logs to Supabase.

---

## Technology Stack

- Python
- Streamlit
- dlib & face_recognition_models (128-D face embeddings)
- scikit-learn (Linear SVC classifier + Euclidean distance check)
- resemblyzer & librosa (256-D voice embeddings & silence-based audio splitting)
- PyTorch
- Supabase (PostgreSQL database)
- bcrypt (Password hashing)
- segno (QR code generation)
- pandas & numpy

---

## Architecture

```text
app.py (Entry Point & ?join-code Query Param)
        │
        ├── login_type == None ──► home_screen.py
        │
        ├── login_type == "student" ──► student_screen.py
        │                                   ├── FaceID Login (dlib + Linear SVC + L2 <= 0.6)
        │                                   ├── New Profile Registration (Face + Optional Voice)
        │                                   └── Student Dashboard (Enroll / Unenroll / Stats)
        │
        └── login_type == "teacher" ──► teacher_screen.py
                                            ├── Teacher Login / Register (bcrypt)
                                            ├── Take Attendance
                                            │       ├── Multi-Photo Face Analysis
                                            │       ├── Bulk Voice Attendance (librosa + resemblyzer)
                                            │       └── Review & Confirm (dialog_attendance_results.py)
                                            ├── Manage Subjects & QR/Link Sharing
                                            └── Attendance Records (Session Summary)
```

---

## Project Structure

```text
SnapClass/
├── .streamlit/
│   └── config.toml
│   └── secrets.toml
├── assets/
│   ├── AttendanceRecord.png
│   ├── EnrollCourse.png
│   ├── Home.png
│   ├── login.png
│   ├── ManageCourse.png
│   ├── Screen Recording.mp4
│   ├── StudentLogin.png
│   ├── TakeAttendance.png
│   └── TeacherRegister.png
├── myenv/
├── src/
│   ├── components/
│   │   ├── dialog_add_photo.py
│   │   ├── dialog_attendance_results.py
│   │   ├── dialog_auto_enroll.py
│   │   ├── dialog_create_subject.py
│   │   ├── dialog_enroll.py
│   │   ├── dialog_share_subject.py
│   │   ├── dialog_voice_attendance.py
│   │   ├── footer.py
│   │   ├── header.py
│   │   └── subject_card.py
│   ├── database/
│   │   ├── config.py
│   │   └── db.py
│   ├── pipelines/
│   │   ├── face_pipeline.py
│   │   └── voice_pipeline.py
│   ├── screens/
│   │   ├── home_screen.py
│   │   ├── student_screen.py
│   │   └── teacher_screen.py
│   └── ui/
│       └── base_layout.py
├── static/
│   ├── css/
│   │   └── style.css
│   ├── fonts/
│   │   └── chison.ttf
│   ├── img/
│   │   ├── app_logo.png
│   │   ├── logo.png
│   │   └── mylogo.png
│   └── js/
│       └── script.js
├── templates/
│   └── index.html
├── .env
├── .gitignore
├── app.py
├── README.md
├── requirements.txt
├── SOLUTION_DESIGN.md
├── sql_bkp.sql
└── vercel.json
```

---

## Prerequisites

### Python

Recommended:

```text
Python 3.10+
```

Verify:

```bash
python --version
```

### Supabase Project

Create a new project in [Supabase](https://supabase.com), open the **SQL Editor**, and run the SQL script in [`sql_bkp.sql`](./sql_bkp.sql) to create all required tables (`teachers`, `students`, `subjects`, `subject_students`, `attendance_logs`) and seed initial data before running the application:

- `teachers` (`teacher_id`, `username`, `password`, `name`)
- `students` (`student_id`, `name`, `face_embedding`, `voice_embedding`)
- `subjects` (`subject_id`, `subject_code`, `name`, `section`, `teacher_id`)
- `subject_students` (`student_id`, `subject_id`)
- `attendance_logs` (`student_id`, `subject_id`, `timestamp`, `is_present`)

---

## Create Virtual Environment

### Windows

```bash
python -m venv myenv
```

Activate:

```bash
.\myenv\Scripts\Activate.ps1
```

### macOS / Linux

```bash
python -m venv myenv
source myenv/bin/activate
```

---

## Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Secrets & Environment Configuration

Create or update `.streamlit/secrets.toml`:

```toml
NEXT_PUBLIC_SUPABASE_URL = "https://<your-project-ref>.supabase.co"
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY = "<your-supabase-publishable-key>"
```

Local `.env` and `.streamlit/secrets.toml` files are ignored via `.gitignore`.

---

## Run The Application

```bash
streamlit run app.py
```

Default Streamlit URL:

```text
http://localhost:8501
```

---
## Deploy to Streamlit Community Cloud

1. **Create the app on Streamlit Community Cloud:**
   - Sign in at [share.streamlit.io](https://share.streamlit.io) with your GitHub account.
   - Click **Create app**, select your repository (`Mohnish5341/SnapClass`), branch (`main`), and main file path (`app.py`).
   - Optionally choose a custom `.streamlit.app` subdomain.

2. **Configure Secrets & Python version:**
   - Open **Advanced settings** before deploying (or go to **Settings → Secrets** after creation).
   - Add your Supabase credentials in the **Secrets** box:

     ```toml
     NEXT_PUBLIC_SUPABASE_URL = "https://<your-project-ref>.supabase.co"
     NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY = "<your-supabase-publishable-key>"
     ```

   - Select a compatible Python version if needed (Community Cloud defaults to Python 3.12).

3. **Deploy and verify:**
   - Click **Deploy!** and monitor the logs until the app starts.
   - If a previous theme was cached in `localStorage` on your browser, test in an incognito window or clear site data for the deployed URL.
---
## Using The Application

### Student Flow

#### Step 1

Open **Student Portal** from the home screen (or open a join link containing `?join-code=<subject_code>`).

#### Step 2

Capture a single face using `st.camera_input`.

The application will:

- Detect faces using `dlib.get_frontal_face_detector()`
- Reject if 0 faces or more than 1 face are detected during login
- Extract a 128-D face embedding and match against the trained Linear SVC model (`<= 0.6` Euclidean distance)

#### Step 3

If the face is recognized:

- Log the student into the Student Dashboard
- Display enrolled subjects with `Total` and `Attended` counts
- Allow enrolling in new subjects via code (`dialog_enroll.py`) or QR link (`dialog_auto_enroll.py`), or unenrolling from a subject

If a single face is detected but not recognized:

- Show the registration form (`Register new Profile`)
- Enter student name and optionally record a voice sample (`st.audio_input`) to extract a 256-D voice embedding
- Save the student to Supabase and retrain the cached face classifier (`train_classifier()`)

---

### Teacher Flow

#### Step 1

Open **Teacher Portal** from the home screen and log in or register a teacher account (`bcrypt` password hashing).

#### Step 2

Under **Manage Subjects**:

- Create a new subject (`subject_code`, `name`, `section`)
- View enrolled student count and total class sessions
- Share the subject join link and QR code (`dialog_share_subject.py`)

#### Step 3

Under **Take Attendance**:

Select a subject and choose one of two attendance methods:

1. **Multi-Photo Face Analysis:**
   - Add photos via camera snapshot or multi-file upload (`jpg`, `png`, `jpeg`) in `dialog_add_photo.py`
   - Click **Run Face Analysis** to scan all staged images
   - Track which photo(s) (`Photo 1`, `Photo 2`, ...) detected each enrolled student

2. **Bulk Voice Attendance:**
   - Open `dialog_voice_attendance.py` and record classroom audio (`st.audio_input`)
   - Split audio on silence (`librosa.effects.split(audio, top_db=30)`) and ignore segments shorter than `0.5s`
   - Extract 256-D embeddings with `resemblyzer.VoiceEncoder` and compare against enrolled students' `voice_embedding` using cosine similarity (`threshold = 0.65`)

#### Step 4

Review the generated attendance table (`Name`, `ID`, `Source`, `Status`) in `dialog_attendance_results.py`:

- Click **Confirm & Save** to insert rows into `attendance_logs`
- Click **Discard** to clear staged results and images

#### Step 5

Under **Attendance Records**:

- View session-level attendance summaries grouped by timestamp (`ts_group`), `Time`, `Subject`, and `Subject Code` (`✅ <present> /<total> Students`).

---

## Biometric Thresholds

Face Recognition Distance Threshold:

```text
0.6 (Euclidean / L2 norm between stored and detected 128-D embedding)
```

Voice Similarity Threshold:

```text
0.65 (Cosine similarity between segment and stored 256-D embedding)
```

Voice Minimum Segment Length:

```text
0.5 seconds (at 16000 Hz sample rate)
```

---

## Design Decisions

### Why Dual Biometrics (FaceID + VoiceID)?

- **FaceID** works well for single-student login/registration and multi-student classroom photos.
- **VoiceID** provides an alternative roll-call mode when students speak in sequence or when camera angles/lighting are challenging.

### Why Linear SVC + Euclidean Distance Gate for FaceID?

- `SVC(kernel='linear', probability=True, class_weight='balanced')` separates identity embeddings cleanly across classes.
- Checking `np.linalg.norm(student_embedding - encoding) <= 0.6` adds a distance check so unmatched faces are not forced into an existing student class.

### Why Silence Splitting + Resemblyzer for Voice Attendance?

- Classroom recordings often contain pauses between students speaking.
- `librosa.effects.split(..., top_db=30)` isolates active speech segments, and `resemblyzer.VoiceEncoder` produces speaker embeddings invariant to exact wording.

### Why QR & Query-Param Auto-Enrollment?

- Teachers can share a URL (`?join-code=<subject_code>`) and QR code (`segno`) so students can enroll quickly without typing codes manually.

---

## Known Limitations

- `dialog_share_subject.py` hardcodes `app_domain = "http://localhost:8501"` by default (with the Streamlit Cloud URL commented out).
- `get_trained_model()` in `src/pipelines/face_pipeline.py` trains across all students in the `students` table and is cached with `@st.cache_resource`.
- `predict_attendance()` checks `student_embedding` at `y_train.index(predicted_id)` (the first matching index in `y_train`).
- `dialog_voice_attendance.py` assigns `st.session_state.voice_attendance_results` inside the student loop.
- `create_teacher()` in `src/database/db.py` places `return response.data` outside the `try` block.
- `teacher_tab_attendance_records()` in `src/screens/teacher_screen.py` returns early without a message when `records` is empty.
- `vercel.json` routes traffic to `app.py`, whereas heavy ML/audio models (`dlib`, `torch`, `resemblyzer`, `librosa`) are better suited to stateful/containerized hosting than serverless functions.

---

## Future Work

- Configure `APP_DOMAIN` via `st.secrets` or environment variables for production QR links
- Support multi-embedding averaging or per-student embedding lists for improved face and voice accuracy
- Add an empty-state message in `teacher_tab_attendance_records()` and fix `create_teacher()` exception handling
- Add export (CSV) and per-student attendance breakdown views for teachers
- Strengthen Supabase Row-Level Security (RLS) policies and authentication boundaries

---

## Demo Flow

1. Launch SnapClass (`streamlit run app.py`)
2. Go to **Teacher Portal**, register/login, and create a subject
3. Share the subject QR code / join link (`dialog_share_subject.py`)
4. Go to **Student Portal**, capture a single face to register a new student profile (with optional voice sample), and enroll in the subject
5. Return to **Teacher Portal** -> **Take Attendance**, add classroom photos or record audio, review results, and click **Confirm & Save**
6. Check **Attendance Records** (teacher) and **Student Dashboard** (student) to verify logged attendance
