from __future__ import annotations

from typing import Any

from .models import AuditLog


def _extract_client_ip(request: Any) -> str | None:
    if request is None:
        return None
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def log_audit_event(
    *,
    action: str,
    resource_type: str,
    resource_id: str = "",
    business=None,
    actor=None,
    metadata: dict[str, Any] | None = None,
    request: Any = None,
) -> AuditLog:
    actor_email = getattr(actor, "email", "") if actor else ""
    user_agent = ""
    if request is not None:
        user_agent = str(request.META.get("HTTP_USER_AGENT", ""))[:512]

    return AuditLog.objects.create(
        business=business,
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        actor_email=actor_email,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id),
        ip_address=_extract_client_ip(request),
        user_agent=user_agent,
        metadata_json=metadata or {},
    )
