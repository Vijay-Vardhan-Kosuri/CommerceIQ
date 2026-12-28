import React from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";

export function LoadingState({ message = "Loading analytics data..." }: { message?: string }) {
  return (
    <div className="card p-8 flex flex-col items-center justify-center text-muted gap-3">
      <RefreshCw className="w-6 h-6 animate-spin text-forest" />
      <p className="text-sm">{message}</p>
    </div>
  );
}

export function ErrorState({
  message = "Failed to load data.",
  onRetry,
}: {
  message?: string;
  onRetry?: () => void;
}) {
  return (
    <div className="card p-6 border-[#fca5a5] bg-[#fef2f2] flex items-center justify-between gap-4">
      <div className="flex items-center gap-3 text-[#991b1b]">
        <AlertTriangle className="w-5 h-5 shrink-0" />
        <p className="text-sm font-medium">{message}</p>
      </div>
      {onRetry && (
        <button type="button" onClick={onRetry} className="btn-secondary">
          Retry
        </button>
      )}
    </div>
  );
}

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="card p-10 text-center flex flex-col items-center gap-2">
      <h3 className="text-base font-semibold text-charcoal">{title}</h3>
      <p className="text-sm text-muted max-w-md">{description}</p>
      {action && <div className="mt-3">{action}</div>}
    </div>
  );
}

export function ConfirmDialog({
  open,
  title,
  message,
  confirmLabel = "Confirm",
  onConfirm,
  onCancel,
  loading = false,
}: {
  open: boolean;
  title: string;
  message: string;
  confirmLabel?: string;
  onConfirm: () => void;
  onCancel: () => void;
  loading?: boolean;
}) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4" role="dialog" aria-modal="true">
      <div className="card max-w-md w-full p-6 space-y-4">
        <h3 className="text-lg font-semibold text-charcoal">{title}</h3>
        <p className="text-sm text-muted">{message}</p>
        <div className="flex justify-end gap-2 pt-2">
          <button type="button" onClick={onCancel} className="btn-secondary" disabled={loading}>
            Cancel
          </button>
          <button type="button" onClick={onConfirm} className="btn-danger" disabled={loading}>
            {loading ? "Processing..." : confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
}

export function KpiCard({
  label,
  value,
  delta,
  helper,
}: {
  label: string;
  value: string;
  delta?: number;
  helper?: string;
}) {
  return (
    <div className="card p-4 flex flex-col justify-between gap-1">
      <span className="text-xs font-medium uppercase tracking-wider text-muted">{label}</span>
      <div className="flex items-baseline justify-between gap-2">
        <span className="text-2xl font-semibold text-charcoal">{value}</span>
        {delta !== undefined && (
          <span
            className={`text-xs font-medium px-2 py-0.5 rounded-full ${
              delta >= 0 ? "bg-forest-soft text-forest" : "bg-[#fee2e2] text-[#991b1b]"
            }`}
          >
            {delta >= 0 ? "+" : ""}
            {delta.toFixed(1)}%
          </span>
        )}
      </div>
      {helper && <span className="text-xs text-muted">{helper}</span>}
    </div>
  );
}
