import LoginFormMB from "../components/LoginForm";
import GoogleLoginButtonMB from "../components/GoogleLoginButton";

export default function LoginPageMB() {
  return (
    <section className="auth-page">
      <LoginFormMB />
      <GoogleLoginButtonMB />
    </section>
  );
}
