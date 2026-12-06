-- WARNING: This schema is for context only and is not meant to be run.
-- Table order and constraints may not be valid for execution.

CREATE TABLE public.teachers (
  teacher_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
  username text NOT NULL UNIQUE,
  password text NOT NULL,
  name text,
  CONSTRAINT teachers_pkey PRIMARY KEY (teacher_id)
);
CREATE TABLE public.students (
  student_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
  name text NOT NULL,
  face_embedding jsonb,
  voice_embedding jsonb,
  CONSTRAINT students_pkey PRIMARY KEY (student_id)
);
CREATE TABLE public.subjects (
  subject_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
  subject_code text NOT NULL,
  name text DEFAULT 'UNKNOWN'::text,
  section text DEFAULT 'N/A'::text,
  teacher_id bigint,
  CONSTRAINT subjects_pkey PRIMARY KEY (subject_id),
  CONSTRAINT subjects_teacher_id_fkey FOREIGN KEY (teacher_id) REFERENCES public.teachers(teacher_id)
);
CREATE TABLE public.subject_students (
  subject_id bigint NOT NULL,
  student_id bigint NOT NULL,
  CONSTRAINT subject_students_pkey PRIMARY KEY (subject_id, student_id),
  CONSTRAINT subject_students_student_id_fkey FOREIGN KEY (student_id) REFERENCES public.students(student_id),
  CONSTRAINT subject_students_subject_id_fkey FOREIGN KEY (subject_id) REFERENCES public.subjects(subject_id)
);
CREATE TABLE public.attendance_logs (
  id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
  timestamp timestamp with time zone DEFAULT now(),
  subject_id bigint,
  student_id bigint,
  is_present boolean DEFAULT true,
  CONSTRAINT attendance_logs_pkey PRIMARY KEY (id),
  CONSTRAINT attendance_logs_subject_id_fkey FOREIGN KEY (subject_id) REFERENCES public.subjects(subject_id),
  CONSTRAINT attendance_logs_student_id_fkey FOREIGN KEY (student_id) REFERENCES public.students(student_id)
);