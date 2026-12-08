
import type { UserMB } from "../../auth/types/authTypes";
import type {
  CourseMB,
  EnrollmentMB,
} from "../../courses/types/courseTypes";

export type RoleMB = {
  id: number;
  name: string;
  code: string;
  description: string | null;
  scope_type: "system" | "course";
  is_system: boolean;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

export type PermissionMB = {
  id: number;
  code: string;
  resource: string;
  action: string;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

export type RoleCreateRequestMB = {
  name: string;
  code: string;
  description?: string | null;
  scope_type: "system" | "course";
};

export type RoleAssignmentRequestMB = {
  user_id: number;
  role_id: number;
  scope_type: "system" | "course";
  scope_id?: number | null;
  starts_at?: string | null;
  expires_at?: string | null;
};


export type UserRoleAssignmentMB = {
  id: number;
  user_id: number;
  role_id: number;
  scope_type: "system" | "course";
  scope_id: number | null;
  assigned_by_user_id: number | null;
  assigned_at: string;
  starts_at: string | null;
  expires_at: string | null;
  is_active: boolean;
};


export type AuditLogMB = {
  id: number;
  user_id: number | null;
  action: string;
  resource_type: string | null;
  resource_id: string | null;
  description: string | null;
  ip_address: string | null;
  created_at: string;
};

export type AdminPaginatedResponseMB<T> = {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
};

export type AdminDashboardStatisticsMB = {
  total_users: number;
  active_users: number;
  total_courses: number;
  published_courses: number;
  total_enrollments: number;
  completed_enrollments: number;
  recent_users: UserMB[];
  recent_courses: CourseMB[];
  recent_enrollments: EnrollmentMB[];
};

export type CourseInstructorMB = {
  assignment_id: number;
  user_id: number;
  username: string;
  first_name: string;
  last_name: string;
  email: string;
  role_id: number;
  role_code: "instructor" | "assistant_instructor";
  assigned_at: string;
};