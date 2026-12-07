type SuccessMessagePropsMB = {
  message?: string;
};

export default function SuccessMessageMB({
  message,
}: SuccessMessagePropsMB) {
  if (!message) return null;

  return (
    <p className="form-success" role="status">
      {message}
    </p>
  );
}
