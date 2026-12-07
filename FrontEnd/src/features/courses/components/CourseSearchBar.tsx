type CourseSearchBarPropsMB = {
  value: string;
  onChange: (value: string) => void;
  onSearch: () => void;
};

export default function CourseSearchBarMB({
  value,
  onChange,
  onSearch,
}: CourseSearchBarPropsMB) {
  return (
    <form
      className="course-search"
      onSubmit={(event) => {
        event.preventDefault();
        onSearch();
      }}
    >
      <input
        type="search"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Search courses by title"
        aria-label="Search courses"
      />

      <button type="submit">Search</button>
    </form>
  );
}
