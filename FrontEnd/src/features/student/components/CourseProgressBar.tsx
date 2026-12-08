type CourseProgressBarPropsMB = {
  percentage: number | string;
};

export default function CourseProgressBarMB({
  percentage,
}: CourseProgressBarPropsMB) {
  const normalizedPercentage = Math.min(
    100,
    Math.max(0, Number(percentage) || 0),
  );

  return (
    <div className="course-progress">
      <div className="course-progress-header">
        <span>Course progress</span>
        <strong>{normalizedPercentage.toFixed(0)}%</strong>
      </div>

      <div
        className="course-progress-track"
        role="progressbar"
        aria-valuenow={normalizedPercentage}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-label="Course progress"
      >
        <div
          className="course-progress-fill"
          style={{ width: `${normalizedPercentage}%` }}
        />
      </div>
    </div>
  );
}