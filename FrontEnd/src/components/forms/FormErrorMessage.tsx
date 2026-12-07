type FormErrorMessagePropsMB = {
  message?: string;
};

export default function FormErrorMessageMB({
  message,
}: FormErrorMessagePropsMB) {
  if (!message) return null;

  return (
    <p className="form-error" role="alert">
      {message}
    </p>
  );
}
