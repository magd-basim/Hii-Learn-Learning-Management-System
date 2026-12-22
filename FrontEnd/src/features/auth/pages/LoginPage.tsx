import LoginFormMB from "../components/LoginForm";
import GoogleLoginButtonMB from "../components/GoogleLoginButton";

export default function LoginPageMB() {
  return (
    <section className="auth-page space-y-5">
      <LoginFormMB />

      <div
        className="flex items-center gap-3 text-xs font-semibold uppercase tracking-wider text-text-muted"
        aria-hidden="true"
      >
        <span className="h-px flex-1 bg-border" />
        <span>Or continue with</span>
        <span className="h-px flex-1 bg-border" />
      </div>

      <GoogleLoginButtonMB />
    </section>
  );
}