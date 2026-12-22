export type CourseMB = {
  id: number;
  title: string;
  slug: string;
  description: string;
  short_description: string | null;
  thumbnail_url: string | null;
  level: "beginner" | "intermediate" | "advanced" | "all_levels";
  language: string;
  price: string | number;
  is_free: boolean;
  status: string;
  visibility: "public" | "unlisted" | "private";
  created_by: number;
  published_at: string | null;
  created_at: string;
  updated_at: string;
};

export type CourseListResponseMB = {
  items: CourseMB[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
};

export type CourseSectionMB = {
  id: number;
  course_id: number;
  title: string;
  description: string | null;
  position: number;
  is_published: boolean;
  created_at: string;
  updated_at: string;
};

export type LessonMB = {
  id: number;
  section_id: number;
  title: string;
  description: string | null;
  content: string | null;
  content_type: "text" | "video" | "external";
  video_url: string | null;
  duration_minutes: number;
  position: number;
  is_preview: boolean;
  is_published: boolean;
  created_at: string;
  updated_at: string;
};

export type EnrollmentMB = {
  id: number;
  student_id: number;
  course_id: number;
  status: "pending" | "active" | "completed" | "cancelled";
  enrolled_at: string;
  activated_at: string | null;
  completed_at: string | null;
  cancelled_at: string | null;
  created_at: string;
  updated_at: string;
};

export type CourseLessonProgressMB = {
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

export type CourseProgressMB = {
  course_id: number;
  course_title: string;
  total_lessons: number;
  completed_lessons: number;
  progress_percentage: number | string;
  last_accessed_lesson_id: number | null;
  last_accessed_lesson_title: string | null;
  last_accessed_at: string | null;
  lesson_progress: CourseLessonProgressMB[];
};