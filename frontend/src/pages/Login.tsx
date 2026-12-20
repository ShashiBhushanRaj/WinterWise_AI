import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { authService } from "../services/authService";
import { getApiErrorMessage } from "../services/api";
import "./Login.css";

export default function Login() {
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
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
    <main className="login-page">
      <div className="login-glow login-glow-one" />
      <div className="login-glow login-glow-two" />

      <div className="login-container">
        <div className="login-brand">
          <div className="brand-icon">❄</div>
          <span>WINTERWISE</span>
        </div>

        <section className="login-card">
          <div className="login-card-top">
            <div className="login-eyebrow">
              <span className="status-dot" />
              WINTER TRAVEL INTELLIGENCE
            </div>

            <h1>
              Welcome back<span>.</span>
            </h1>

            <p className="login-subtitle">
              Your next journey starts with being prepared. Sign in to continue.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="login-form">
            <div className="login-field">
              <label htmlFor="email">Email address</label>

              <div className="login-input-wrapper">
                <span className="input-icon">✉</span>
                <input
                  id="email"
                  type="email"
                  autoComplete="email"
                  required
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  placeholder="you@example.com"
                />
              </div>
            </div>

            <div className="login-field">
              <label htmlFor="password">Password</label>

              <div className="login-input-wrapper">
                <span className="input-icon">♙</span>
                <input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  autoComplete="current-password"
                  required
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  placeholder="Enter your password"
                />

                <button
                  type="button"
                  className="password-toggle"
                  onClick={() => setShowPassword((value) => !value)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                >
                  {showPassword ? "Hide" : "Show"}
                </button>
              </div>
            </div>

            {error && (
              <div className="login-error" role="alert">
                <span>!</span>
                {error}
              </div>
            )}

            <button type="submit" disabled={loading} className="login-submit">
              {loading ? (
                <>
                  <span className="login-spinner" />
                  Signing you in...
                </>
              ) : (
                <>
                  Sign in to WINTERWISE
                  <span>→</span>
                </>
              )}
            </button>
          </form>

          <div className="login-divider">
            <span />
            <p>NEW JOURNEY AHEAD?</p>
            <span />
          </div>

          <p className="login-register">
            Don't have an account?
            <Link to="/register"> Create account →</Link>
          </p>
        </section>

        <footer className="login-footer">
          <span>❄</span> Travel smarter. Stay safer. Explore further.
        </footer>
      </div>
    </main>
  );
}
