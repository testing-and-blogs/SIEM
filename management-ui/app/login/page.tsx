import { loginAction } from "../actions/auth";

type LoginPageProps = {
  searchParams?: {
    error?: string;
    message?: string;
    next?: string;
  };
};

function friendlyError(error: string | undefined): string | null {
  if (!error) {
    return null;
  }
  if (error === "missing_token") {
    return "Access token is required.";
  }
  if (error === "invalid_token") {
    return "Token verification failed. Use a valid Keycloak access token.";
  }
  return decodeURIComponent(error);
}

function friendlyMessage(message: string | undefined): string | null {
  if (!message) {
    return null;
  }
  if (message === "signed_out") {
    return "You are signed out.";
  }
  return decodeURIComponent(message);
}

export default function LoginPage({ searchParams }: LoginPageProps) {
  const error = friendlyError(searchParams?.error);
  const message = friendlyMessage(searchParams?.message);
  const nextPath = searchParams?.next ?? "/";

  return (
    <div className="login-page">
      <section className="login-card">
        <p className="kicker">SIEM Control Plane</p>
        <h1>Sign In</h1>
        <p className="subtitle">
          Paste a Keycloak access token to enter the management portal.
        </p>

        {message ? <div className="banner ok">{message}</div> : null}
        {error ? <div className="banner err">{error}</div> : null}

        <form action={loginAction} className="stack">
          <input type="hidden" name="next" value={nextPath} />
          <label htmlFor="access_token">Access token</label>
          <textarea
            id="access_token"
            name="access_token"
            rows={8}
            placeholder="eyJhbGciOiJSUzI1NiIsInR5cCI..."
            required
          />
          <button type="submit">Sign in</button>
        </form>
      </section>
    </div>
  );
}
