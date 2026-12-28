import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useNavigate } from "react-router-dom";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { useAuth } from "../hooks/useAuth";

const loginSchema = z.object({
  email: z.string().email("Enter a valid email address"),
  password: z.string().min(6, "Password must be at least 6 characters"),
});

type LoginFormValues = z.infer<typeof loginSchema>;

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [serverError, setServerError] = useState("");

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  });

  const onSubmit = async (values: LoginFormValues) => {
    setServerError("");
    try {
      await login(values.email, values.password);
      navigate("/");
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { error?: { message?: string }; detail?: string } } })?.response?.data?.error
          ?.message ||
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Invalid credentials. Please try again.";
      setServerError(msg);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-canvas p-4">
      <div className="card max-w-md w-full p-8 space-y-6">
        <div>
          <div className="w-10 h-10 rounded-md bg-forest text-white flex items-center justify-center font-bold mb-3">
            CQ
          </div>
          <h1 className="text-xl font-bold text-charcoal">Sign in to CommerceIQ</h1>
          <p className="text-sm text-muted mt-1">Enterprise E-Commerce Analytics & Intelligence</p>
        </div>

        {serverError && (
          <div className="p-3 rounded-md bg-[#fef2f2] border border-[#fca5a5] text-xs text-[#991b1b]">
            {serverError}
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-charcoal mb-1" htmlFor="email">
              Email Address
            </label>
            <input id="email" type="email" className="input-field" placeholder="admin@ecom.local" {...register("email")} />
            {errors.email && <p className="text-xs text-[#b91c1c] mt-1">{errors.email.message}</p>}
          </div>

          <div>
            <label className="block text-xs font-medium text-charcoal mb-1" htmlFor="password">
              Password
            </label>
            <input
              id="password"
              type="password"
              className="input-field"
              placeholder="••••••••"
              {...register("password")}
            />
            {errors.password && <p className="text-xs text-[#b91c1c] mt-1">{errors.password.message}</p>}
          </div>

          <button type="submit" disabled={isSubmitting} className="btn-primary w-full">
            {isSubmitting ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className="pt-2 border-t border-border text-xs text-muted flex items-center justify-between">
          <span>Demo: superadmin@ecom.local / DemoPass123!</span>
          <Link to="/register" className="text-forest font-medium hover:underline">
            Create account
          </Link>
        </div>
      </div>
    </div>
  );
}
