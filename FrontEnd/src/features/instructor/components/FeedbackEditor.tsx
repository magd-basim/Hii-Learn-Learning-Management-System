type FeedbackEditorPropsMB = {
  value: string;
  onChange: (value: string) => void;
  disabled?: boolean;
};

export default function FeedbackEditorMB({
  value,
  onChange,
  disabled = false,
}: FeedbackEditorPropsMB) {
  return (
    <div className="instructor-form-field">
      <label htmlFor="submission-feedback">
        Instructor feedback
      </label>

      <textarea
        id="submission-feedback"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        maxLength={10000}
        rows={6}
        disabled={disabled}
        placeholder="Write constructive feedback for the student..."
      />

      <small>{value.length} / 10000 characters</small>
    </div>
  );
}