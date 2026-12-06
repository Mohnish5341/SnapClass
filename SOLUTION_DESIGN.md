# Solution Design — SnapClass

## Problem Statement

Taking classroom attendance manually slows down lectures, increases administrative overhead, and makes proxy attendance harder to detect. Installing dedicated fingerprint or RFID hardware in every classroom is costly and inflexible.

This results in:

- Lost teaching time during roll calls
- Manual data entry errors when tracking sessions across subjects
- Inconsistent visibility into student attendance statistics

The goal is to provide a software-first attendance system that uses facial recognition and voice speaker embeddings alongside course/QR enrollment and Supabase storage.

---

## Assumptions

### Biometric Inputs

- **FaceID login & registration** expects a single clear face in the frame (`num_faces == 1`). Zero faces or multiple faces trigger warnings during login.
- **Classroom photo attendance** can process one or multiple images (`jpg`, `png`, `jpeg`) captured via camera or uploaded from disk.
- **Voice attendance** expects classroom audio containing speech segments separated by silence (`top_db=30`), with each valid speech segment lasting at least `0.5s` at `16000 Hz`.

### Database & Authentication

- Supabase is used as the backend database with tables for `teachers`, `students`, `subjects`, `subject_students`, and `attendance_logs`.
- Teacher passwords are hashed with `bcrypt` before inserting into `teachers` and verified with `bcrypt.checkpw` during login.
- Students authenticate via FaceID rather than username/password.

### Session Grouping

- In `get_teacher_subjects()` and `teacher_tab_attendance_records()`, attendance sessions are identified by `timestamp` values on `attendance_logs` (grouped by `ts.split(".")[0]` in the records view).

---

## System Architecture

### High-Level Architecture

```text
+-----------------------------------------------------------------------------+
|                            CLIENT / BROWSER LAYER                           |
|                                                                             |
|   Streamlit UI (app.py)                  Landing Assets (templates/ & static) |
|   - Camera / Audio / File Inputs          - index.html, style.css, script.js|
|   - Modals, Cards, Session State          - chison.ttf, app_logo.png, logo.png|
+----------------------+------------------------------------------------------+
                       |
                       v
+-----------------------------------------------------------------------------+
|                        APPLICATION & ROUTING LAYER                          |
|                                  app.py                                     |
|  - Sets page_config & st.session_state['login_type']                        |
|  - Routes to home_screen.py | student_screen.py | teacher_screen.py       |
|  - Intercepts ?join-code=<subject_code> query params for auto-enrollment    |
+----------+--------------------------------------------------------+---------+
           |                                                        |
           v                                                        v
+-----------------------------+                         +---------------------+
|      AI PIPELINES (src/)    |                         | DATA LAYER (src/db) |
|                             |                         |                     |
|  face_pipeline.py           |                         | config.py           |
|  - dlib frontal detector    |<----------------------->| - st.secrets client |
|  - 68-point pose predictor  |                         |                     |
|  - 128-D face descriptor    |                         | db.py               |
|  - sklearn Linear SVC       |                         | - Teacher auth/hash |
|  - L2 distance <= 0.6       |                         | - Student & subject |
|                             |                         |   CRUD              |
|  voice_pipeline.py          |                         | - Attendance logs   |
|  - librosa.load (16kHz)     |                         +----------+----------+
|  - effects.split (top_db=30)|                                    |
|  - resemblyzer 256-D embed  |                                    v
|  - cosine sim >= 0.65       |                         +---------------------+
+-----------------------------+                         | SUPABASE POSTGRESQL |
                                                        | - teachers          |
                                                        | - students          |
                                                        | - subjects          |
                                                        | - subject_students  |
                                                        | - attendance_logs   |
                                                        +---------------------+
```

### FaceID & Photo Attendance Flow

```text
Classroom Photo / Camera Frame
        │
        ▼
get_face_embeddings(image_np)
        │
        ├── dlib.get_frontal_face_detector()
        ├── dlib.shape_predictor()
        └── dlib.face_recognition_model_v1() ──► 128-D Embedding Vector
                                                        │
                                                        ▼
                                            get_trained_model()
                                            (Linear SVC on students.face_embedding)
                                                        │
                                                        ▼
                                            Euclidean Norm Check
                                            || emb_train - emb_query ||_2 <= 0.6
                                                        │
                                                 ┌──────┴──────┐
                                                 │ Match       │ No Match
                                                 ▼             ▼
                                            Student ID    Unrecognized
```

### Voice Attendance Flow

```text
Classroom Audio (st.audio_input)
        │
        ▼
librosa.load(io.BytesIO(audio_bytes), sr=16000)
        │
        ▼
librosa.effects.split(audio, top_db=30)
        │
        ▼
Filter Segments >= 0.5s
        │
        ▼
preprocess_wav() ──► resemblyzer.VoiceEncoder() ──► 256-D Embedding
                                                          │
                                                          ▼
                                          Cosine Similarity vs. Enrolled Students
                                          (threshold >= 0.65)
                                                          │
                                                          ▼
                                          Keep Best Score per student_id
                                                          │
                                                          ▼
                                          Review Table (dialog_attendance_results.py)
                                                          │
                                                          ▼
                                          create_attendance() ──► attendance_logs
```

---

## Project Modules & Responsibilities

### Entry Point (`app.py`)

- Sets Streamlit page config (`page_title` and `page_icon`).
- Initializes `st.session_state['login_type'] = None`.
- Routes to `home_screen()`, `student_screen()`, or `teacher_screen()`.
- Handles `st.query_params.get('join-code')` by switching `login_type` to `'student'` and opening `auto_enroll_dialog(join_code)` once logged in as a student.

### Database Layer (`src/database/`)

- `config.py`: Initializes `supabase` client using `st.secrets["NEXT_PUBLIC_SUPABASE_URL"]` and `st.secrets["NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY"]`.
- `db.py`:
  - Teacher helpers: `hash_pass`, `check_pass`, `check_teacher_exists`, `create_teacher`, `teacher_login`
  - Student helpers: `get_all_students`, `create_student`
  - Subject & enrollment helpers: `create_subject`, `get_teacher_subjects`, `enroll_student_to_subject`, `unenroll_student_to_subject`, `get_student_subjects`
  - Attendance helpers: `get_student_attendance`, `create_attendance`, `get_attendance_for_teacher`

### AI Pipelines (`src/pipelines/`)

- `face_pipeline.py`:
  - `load_dlib_models()`: Cached (`@st.cache_resource`) frontal face detector, 68-point shape predictor, and face recognition model v1.
  - `get_face_embeddings(image_np)`: Detects faces (`detector(image_np, 1)`) and computes 128-D descriptors.
  - `get_trained_model()` & `train_classifier()`: Builds and caches a linear `SVC(kernel='linear', probability=True, class_weight='balanced')` from student `face_embedding` records.
  - `predict_attendance(class_image_np)`: Predicts student IDs using the SVC (when `>= 2` students exist, or the single student ID when 1 exists) and verifies `np.linalg.norm(student_embedding - encoding) <= 0.6`.
- `voice_pipeline.py`:
  - `load_voice_encoder()`: Cached (`@st.cache_resource`) `resemblyzer.VoiceEncoder()`.
  - `get_voice_embedding(audio_bytes)`: Loads audio at `16000 Hz` via `librosa.load`, runs `preprocess_wav(audio)`, and returns a 256-D embedding list.
  - `cosine_similarity(a, b)` & `identify_speaker(new_embedding, candidates_dict, threshold=0.65)`: Finds highest cosine similarity above `0.65`.
  - `process_bulk_audio(audio_bytes, candidates_dict, threshold=0.65)`: Splits audio with `librosa.effects.split(audio, top_db=30)`, skips segments `< 0.5s`, embeds each segment, and stores the best score per `student_id`.

### Screens, Components & UI (`src/screens/`, `src/components/`, `src/ui/`)

- `home_screen.py`: Displays Student Portal and Teacher Portal cards/buttons.
- `student_screen.py`: Handles camera FaceID login, new student registration (face + optional voice), and the student dashboard (`Total` vs. `Attended` counts per subject, enroll/unenroll).
- `teacher_screen.py`: Handles teacher login/registration and three tabs: **Take Attendance**, **Manage Subjects**, and **Attendance Records**.
- `dialog_*.py`, `header.py`, `footer.py`, `subject_card.py`: Reusable dialogs and UI elements.
- `base_layout.py`: Injects custom CSS, Google Fonts (`Climate Crisis` and `Outfit`), background themes, and button styles.
- `templates/index.html`, `static/css/style.css`, `static/js/script.js`, `static/fonts/chison.ttf`, `static/img/*`: Landing page template and static assets.

---

## Biometric Ingestion & Matching Strategy

### Facial Embeddings

- Stored as a 128-element numeric list in `students.face_embedding`.
- Matched using a linear SVM plus an explicit Euclidean distance check (`<= 0.6`) so out-of-distribution faces are rejected rather than misclassified into an existing student.

### Voice Embeddings

- Stored as a 256-element numeric list in `students.voice_embedding` (optional during student registration).
- During voice attendance, `librosa.effects.split(audio, top_db=30)` isolates utterances, segments shorter than `0.5s` are ignored, and cosine similarity (`>= 0.65`) determines speaker match.

---

## Attendance Review & Confirmation Workflow

Both **Run Face Analysis** and **Use Voice Attendance** construct:

1. A display `DataFrame` with columns: `Name`, `ID`, `Source`, and `Status` (`✅ Present` or `❌ Absent`).
2. A list of attendance log dictionaries containing `student_id`, `subject_id`, `timestamp`, and `is_present`.

In `dialog_attendance_results.py` (`show_attendance_result`), teachers review the table before calling `create_attendance(logs)` to insert records into `attendance_logs`, or discard the results.

---

## Trade-Off Analysis

### Linear SVC + Euclidean Distance vs. Distance-Only Matching

- **Pros:** Combines multi-class boundary separation (`SVC`) with an explicit distance threshold (`0.6`) to reject unknown faces.
- **Cons:** Requires retraining (`train_classifier()`) when new students are added, and currently looks up the first embedding for `predicted_id` via `y_train.index(predicted_id)`.

### Silence Splitting (`librosa.effects.split`) vs. Manual Per-Student Recording

- **Pros:** Allows a single classroom recording where multiple students speak sequentially.
- **Cons:** Overlapping speech or noisy classrooms with `top_db=30` can merge or split utterances imperfectly, and short utterances under `0.5s` are skipped.

### In-Process ML Caching (`@st.cache_resource`) vs. External Inference Service

- **Pros:** Keeps the app self-contained in Python without extra microservices.
- **Cons:** Increases memory/CPU requirements on the host running Streamlit and makes serverless deployment (such as `vercel.json`) unsuitable for heavy ML/audio workloads.

---

## Known Limitations & Caveats

- `dialog_share_subject.py` uses `app_domain = "http://localhost:8501"` unless updated.
- `dialog_voice_attendance.py` sets `st.session_state.voice_attendance_results` inside the `for` loop over `enrolled_students`.
- `create_teacher()` in `src/database/db.py` has `return response.data` outside the `try` block, risking an `UnboundLocalError` on database insert failure.
- `teacher_tab_attendance_records()` in `src/screens/teacher_screen.py` returns early without displaying an empty-state message when `records` is empty.
- `config.py` uses `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` in `st.secrets`; ensure Supabase Row-Level Security (RLS) policies match your intended access model.

---

## Future Improvements

- Externalize `app_domain` into `st.secrets` or environment variables
- Store multiple embeddings per student (or compute mean/centroid embeddings) and improve lookup beyond `y_train.index(predicted_id)`
- Move `st.session_state.voice_attendance_results` outside the loop in `dialog_voice_attendance.py` and fix error/empty handling in `db.py` and `teacher_screen.py`
- Add CSV export and per-student attendance analytics in the teacher portal
- Deploy on a persistent container or Streamlit hosting environment rather than serverless functions

---

## Conclusion

SnapClass combines facial recognition, voice embeddings, QR/code course enrollment, and Supabase persistence into a cohesive Streamlit workflow for classrooms. Its modular `src/` layout makes it straightforward to extend thresholds, reporting, and deployment configuration as classroom needs grow.