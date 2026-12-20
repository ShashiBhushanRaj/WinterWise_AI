import { useEffect, useState } from "react";
import { Navigate, Outlet } from "react-router-dom";
import { authService } from "../../services/authService";
import { getAccessToken } from "../../services/api";

export default function ProtectedRoute() {
  const [status, setStatus] = useState<
    "checking" | "authenticated" | "unauthenticated"
  >("checking");

  useEffect(() => {
    let active = true;

    const verifySession = async () => {
      if (!getAccessToken()) {
        if (active) setStatus("unauthenticated");
        return;
      }

      try {
        await authService.getCurrentUser();

        if (active) setStatus("authenticated");
      } catch {
        authService.logout();

        if (active) setStatus("unauthenticated");
      }
    };

    void verifySession();

    return () => {
      active = false;
    };
  }, []);

  if (status === "checking") {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-950 text-white">
        Checking your session...
      </div>
    );
  }

  if (status === "unauthenticated") {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}
