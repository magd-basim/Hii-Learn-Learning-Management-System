import type {
  CourseMB,
  CourseSectionMB,
  LessonMB,
} from "../../courses/types/courseTypes";

import type {
  SubmissionFileMB,
} from "../../student/types/studentTypes";


export type InstructorCourseMB = CourseMB;

export type CourseCreateRequestMB = {
  title: string;
  description: string;
  short_description?: string | null;
  thumbnail_url?: string | null;
  level: "beginner" | "intermediate" | "advanced" | "all_levels";
  language: string;
  price: number;
  is_free: boolean;
  visibility: "public" | "unlisted" | "private";
};

export type CourseUpdateRequestMB =
  Partial<CourseCreateRequestMB>;

export type SectionCreateRequestMB = {
  title: string;
  description?: string | null;
};

export type LessonCreateRequestMB = {
  title: string;
  description?: string | null;
  content?: string | null;
  content_type: "text" | "video" | "external";
  video_url?: string | null;
  duration_minutes: number;
  is_preview: boolean;
};

export type AssignmentMB = {
  id: number;
  course_id: number;
  lesson_id: number | null;
  created_by: number;
  title: string;
  description: string | null;
  instructions: string;
  max_score: string | number;
  due_date: string | null;
  allow_late_submission: boolean;
  allow_resubmission: boolean;
  max_attempts: number;
  status: "draft" | "published" | "closed";
  created_at: string;
  updated_at: string;
};

export type AssignmentCreateRequestMB = {
  title: string;
  description?: string | null;
  instructions: string;
  lesson_id?: number | null;
  max_score: number;
  due_date?: string | null;
  allow_late_submission: boolean;
  allow_resubmission: boolean;
  max_attempts: number;
};

export type SubmissionMB = {
  id: number;
  assignment_id: number;
  student_id: number;
  attempt_number: number;
  text_answer: string | null;
  submitted_at: string;
  is_late: boolean;
  status: "submitted" | "under_review" | "graded" | "returned";
  created_at: string;
  updated_at: string;
  submission_files: SubmissionFileMB[];
};

export type GradeMB = {
  id: number;
  submission_id: number;
  graded_by: number;
  score: string | number;
  feedback: string | null;
  graded_at: string;
  created_at: string;
  updated_at: string;
};

export type CourseProgressMB = {
  [key: string]: unknown;
};

export type InstructorContentMB = {
  sections: CourseSectionMB[];
  lessons: LessonMB[];
};
