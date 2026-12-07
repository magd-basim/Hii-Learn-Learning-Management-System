
import { useState } from "react";
import {
  useLocation,
  useNavigate,
} from "react-router-dom";
import { useAuthMB } from "../../auth/context/AuthContext";
import {
  enrollInCourseMB,
  getMyCourseEnrollmentMB,
} from "../api/enrollmentApi";
import { handleApiErrorMB } from "../../../lib/axios";

type CourseEnrollmentButtonPropsMB = {
  courseId: number;
};

export default function CourseEnrollmentButtonMB({
  courseId,
}: CourseEnrollmentButtonPropsMB) {
  const { isAuthenticated } = useAuthMB();
  const navigate = useNavigate();
  const location = useLocation();

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [enrollmentStatus, setEnrollmentStatus] =
    useState<string | null>(null);

  async function handleEnrollMB() {
    if (!isAuthenticated) {
      navigate("/login", {
        state: { from: location },
      });
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      const enrollment = await enrollInCourseMB(courseId);
      setEnrollmentStatus(enrollment.status);
      setMessage("Your enrollment request was received.");
    } catch (requestError) {
      try {
        const existingEnrollment =
          await getMyCourseEnrollmentMB(courseId);

        setEnrollmentStatus(existingEnrollment.status);
        setMessage(
          `Your current enrollment status is ${existingEnrollment.status}.`,
        );
      } catch {
        setError(handleApiErrorMB(requestError));
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="enrollment-action">
      <button
        type="button"
        onClick={handleEnrollMB}
        disabled={
          isSubmitting ||
          enrollmentStatus === "active" ||
          enrollmentStatus === "completed"
        }
      >
        {isSubmitting
          ? "Processing..."
          : enrollmentStatus === "active"
            ? "Enrolled"
            : enrollmentStatus === "completed"
              ? "Course completed"
              : "Enroll in course"}
      </button>

      {message && <p className="form-success">{message}</p>}
      {error && <p className="form-error">{error}</p>}
    </div>
  );
}
