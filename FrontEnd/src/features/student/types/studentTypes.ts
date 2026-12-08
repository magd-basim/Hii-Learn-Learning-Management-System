
import type {
  CourseMB,
  CourseProgressMB,
  EnrollmentMB,
  LessonMB,
  CourseSectionMB,
} from "../../courses/types/courseTypes";

export type StudentEnrollmentMB = EnrollmentMB & {
  course?: CourseMB;
};

export type StudentCourseMB = {
  enrollment: EnrollmentMB;
  course: CourseMB;
  progress: CourseProgressMB | null;
};

export type StudentLearningOverviewMB = {
  course_id: number;
  course_title: string;
  total_lessons: number;
  completed_lessons: number;
  progress_percentage: number | string;
  last_accessed_lesson_id: number | null;
  last_accessed_lesson_title: string | null;
  last_accessed_at: string | null;
  lesson_progress: LessonProgressMB[];
};

export type LessonProgressMB = {
  id: number;
  student_id: number;
  lesson_id: number;
  course_id: number;
  is_completed: boolean;
  completed_at: string | null;
  last_accessed_at: string | null;
  created_at: string;
  updated_at: string;
};

export type StudentCourseContentMB = {
  course: CourseMB;
  sections: CourseSectionMB[];
  lessons: LessonMB[];
};

export type AssignmentMB = {
  id: number;
  course_id: number;
  lesson_id: number | null;
  created_by: number;
  title: string;
  description: string | null;
  instructions: string;
  max_score: number | string;
  due_date: string | null;
  allow_late_submission: boolean;
  allow_resubmission: boolean;
  max_attempts: number;
  status: "draft" | "published" | "closed";
  created_at: string;
  updated_at: string;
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
  submission_files?: SubmissionFileMB[];
};

export type SubmissionFileMB = {
  id: number;
  submission_id: number;
  file_id: number;
  created_at: string;
};

export type SubmissionCreateRequestMB = {
  text_answer?: string | null;
  file_ids: number[];
};

export type GradeMB = {
  id: number;
  submission_id: number;
  graded_by: number;
  score: number | string;
  feedback: string | null;
  graded_at: string;
  created_at: string;
  updated_at: string;
};

export type StudentGradeSummaryMB = {
  course_id: number;
  total_submissions: number;
  graded_submissions: number;
  average_score: number | string | null;
  grades: GradeMB[];
};

export type CertificateMB = {
  id: number;
  student_id: number;
  course_id: number;
  enrollment_id: number;
  certificate_number: string;
  verification_code: string;
  issued_at: string;
  certificate_file_url: string;
  status: "active" | "revoked";
  revoked_at: string | null;
  revocation_reason: string | null;
  created_at: string;
};

export type CertificateVerificationMB = {
  is_valid: boolean;
  certificate_number: string | null;
  course_title: string | null;
  student_name: string | null;
  issued_at: string | null;
  status: "active" | "revoked" | null;
};

export type NotificationMB = {
  id: number;
  user_id: number;
  title: string;
  message: string;
  notification_type: string;
  related_resource_type: string | null;
  related_resource_id: number | null;
  is_read: boolean;
  read_at: string | null;
  created_at: string;
};

export type AnnouncementMB = {
  id: number;
  course_id: number;
  created_by: number;
  title: string;
  content: string;
  is_published: boolean;
  published_at: string | null;
  created_at: string;
  updated_at: string;
};

export type DiscussionThreadMB = {
  id: number;
  course_id: number;
  lesson_id: number | null;
  created_by: number;
  title: string;
  content: string;
  status: string;
  created_at: string;
  updated_at: string;
};

export type DiscussionReplyMB = {
  id: number;
  thread_id: number;
  created_by: number;
  content: string;
  parent_reply_id: number | null;
  created_at: string;
  updated_at: string;
};

export type StoredFileMB = {
  id: number;
  original_name: string;
  mime_type: string;
  file_extension: string;
  file_size: number;
  storage_provider: string;
  created_at: string;
};

export type StoredFileUploadResponseMB = {
  file: StoredFileMB;
  file_url: string;
};

export type PaginatedResponseMB<T> = {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
};

export type NotificationCountMB = {
  unread_count?: number;
  count?: number;
  total?: number;
};
