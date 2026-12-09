type FormErrorMessagePropsMB = {
  message?: string;
  id?: string;
};

export default function FormErrorMessageMB({
  message,
  id,
}: FormErrorMessagePropsMB) {
  if (!message) {
    return null;
  }

  return (
    <p
      id={id}
      className="form-error"
      role="alert"
      aria-live="assertive"
    >
      {message}
    </p>
  );
}