import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { authService } from "../services/authService";
import { getApiErrorMessage } from "../services/api";
import "./Register.css";

export default function Register() {
  const navigate = useNavigate();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const strength = [
    password.length >= 12,
    /[A-Z]/.test(password),
    /[a-z]/.test(password),
    /\d/.test(password),
    /[^A-Za-z0-9]/.test(password),
  ].filter(Boolean).length;

  const strengthLabel =
    strength <= 2
      ? "Weak"
      : strength <= 3
        ? "Fair"
        : strength <= 4
          ? "Good"
          : "Strong";

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError("");

    if (password.length < 12) {
      setError("Password must contain at least 12 characters.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);

    try {
      await authService.register({
        full_name: fullName.trim(),
        email: email.trim(),
        password,
      });

      await authService.login({
        email: email.trim(),
        password,
      });

      navigate("/dashboard", { replace: true });
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="register-page">
      <div className="register-glow register-glow-one" />
      <div className="register-glow register-glow-two" />

      <div className="register-container">
        <div className="register-brand">
          <div className="register-brand-icon">❄</div>
          <span>WINTERWISE</span>
        </div>

        <section className="register-card">
          <div className="register-eyebrow">
            <span className="register-status-dot" />
            START YOUR WINTER JOURNEY
          </div>

          <h1>
            Create your account<span>.</span>
          </h1>

          <p className="register-subtitle">
            Join WINTERWISE and travel smarter, safer and better prepared.
          </p>

          <form onSubmit={handleSubmit} className="register-form">
            <div className="register-field">
              <label htmlFor="fullName">Full name</label>
              <input
                id="fullName"
                type="text"
                autoComplete="name"
                required
                maxLength={120}
                value={fullName}
                onChange={(event) => setFullName(event.target.value)}
                placeholder="Enter your full name"
              />
            </div>

            <div className="register-field">
              <label htmlFor="registerEmail">Email address</label>
              <input
                id="registerEmail"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="you@example.com"
              />
            </div>

            <div className="register-field">
              <label htmlFor="registerPassword">Password</label>

              <div className="register-password-wrapper">
                <input
                  id="registerPassword"
                  type={showPassword ? "text" : "password"}
                  autoComplete="new-password"
                  minLength={12}
                  required
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  placeholder="Create a strong password"
                />

                <button
                  type="button"
                  onClick={() => setShowPassword((value) => !value)}
                  className="register-toggle"
                >
                  {showPassword ? "Hide" : "Show"}
                </button>
              </div>

              {password.length > 0 && (
                <div className="password-strength">
                  <div className="strength-bars">
                    {[1, 2, 3, 4, 5].map((level) => (
                      <span
                        key={level}
                        className={level <= strength ? "strength-active" : ""}
                      />
                    ))}
                  </div>
                  <p>
                    Password strength: <strong>{strengthLabel}</strong>
                  </p>
                </div>
              )}

              <small>Use at least 12 characters.</small>
            </div>

            <div className="register-field">
              <label htmlFor="confirmPassword">Confirm password</label>

              <div className="register-password-wrapper">
                <input
                  id="confirmPassword"
                  type={showConfirmPassword ? "text" : "password"}
                  autoComplete="new-password"
                  required
                  value={confirmPassword}
                  onChange={(event) => setConfirmPassword(event.target.value)}
                  placeholder="Re-enter your password"
                />

                <button
                  type="button"
                  onClick={() => setShowConfirmPassword((value) => !value)}
                  className="register-toggle"
                >
                  {showConfirmPassword ? "Hide" : "Show"}
                </button>
              </div>

              {confirmPassword.length > 0 && (
                <small
                  className={
                    password === confirmPassword
                      ? "password-match"
                      : "password-no-match"
                  }
                >
                  {password === confirmPassword
                    ? "Passwords match"
                    : "Passwords do not match"}
                </small>
              )}
            </div>

            {error && (
              <div className="register-error" role="alert">
                <span>!</span>
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="register-submit"
            >
              {loading ? "Creating your account..." : "Create your account"}
              {!loading && <span>→</span>}
            </button>
          </form>

          <div className="register-divider">
            <span />
            <p>ALREADY PART OF WINTERWISE?</p>
            <span />
          </div>

          <p className="register-login">
            Already registered?
            <Link to="/login"> Sign in →</Link>
          </p>
        </section>

        <footer className="register-footer">
          ❄ Travel smarter. Stay safer. Explore further.
        </footer>
      </div>
    </main>
  );
}
