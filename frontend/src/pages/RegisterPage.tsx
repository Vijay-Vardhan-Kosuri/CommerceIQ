import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useNavigate } from "react-router-dom";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { useAuth } from "../hooks/useAuth";

const registerSchema = z.object({
  full_name: z.string().min(2, "Full name is required"),
  email: z.string().email("Enter a valid email address"),
  business_name: z.string().min(2, "Business name is required"),
  password: z.string().min(8, "Password must be at least 8 characters"),
});

type RegisterFormValues = z.infer<typeof registerSchema>;

export function RegisterPage() {
  const { register: registerUser } = useAuth();
  const navigate = useNavigate();
  const [serverError, setServerError] = useState("");

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
  });

  const onSubmit = async (values: RegisterFormValues) => {
    setServerError("");
    try {
      await registerUser(values);
      navigate("/");
    } catch {
      setServerError("Registration failed. Please verify your details or try another email.");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-canvas p-4">
      <div className="card max-w-md w-full p-8 space-y-6">
        <div>
          <h1 className="text-xl font-bold text-charcoal">Create Workspace Account</h1>
          <p className="text-sm text-muted mt-1">Start analyzing your e-commerce performance</p>
        </div>

        {serverError && (
          <div className="p-3 rounded-md bg-[#fef2f2] border border-[#fca5a5] text-xs text-[#991b1b]">
            {serverError}
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-xs font-medium mb-1">Full Name</label>
            <input className="input-field" {...register("full_name")} />
            {errors.full_name && <p className="text-xs text-[#b91c1c] mt-1">{errors.full_name.message}</p>}
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Work Email</label>
            <input type="email" className="input-field" {...register("email")} />
            {errors.email && <p className="text-xs text-[#b91c1c] mt-1">{errors.email.message}</p>}
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Business Name</label>
            <input className="input-field" {...register("business_name")} />
            {errors.business_name && <p className="text-xs text-[#b91c1c] mt-1">{errors.business_name.message}</p>}
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Password</label>
            <input type="password" className="input-field" {...register("password")} />
            {errors.password && <p className="text-xs text-[#b91c1c] mt-1">{errors.password.message}</p>}
          </div>

          <button type="submit" disabled={isSubmitting} className="btn-primary w-full">
            {isSubmitting ? "Creating account..." : "Register"}
          </button>
        </form>

        <p className="text-xs text-muted text-center">
          Already have an account?{" "}
          <Link to="/login" className="text-forest font-medium hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
