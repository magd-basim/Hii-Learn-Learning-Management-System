type CourseFiltersPropsMB = {
  level: string;
  onLevelChange: (level: string) => void;
};

export default function CourseFiltersMB({
  level,
  onLevelChange,
}: CourseFiltersPropsMB) {
  return (
    <div className="course-filters">
      <label htmlFor="course-level">Course level</label>

      <select
        id="course-level"
        value={level}
        onChange={(event) => onLevelChange(event.target.value)}
      >
        <option value="">All levels</option>
        <option value="beginner">Beginner</option>
        <option value="intermediate">Intermediate</option>
        <option value="advanced">Advanced</option>
        <option value="all_levels">All levels</option>
      </select>
    </div>
  );
}
