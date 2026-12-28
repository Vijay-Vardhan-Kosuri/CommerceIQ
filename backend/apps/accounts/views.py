from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.audit.services import log_audit_event
from apps.rbac.models import Role, UserRole
from apps.rbac.permissions import HasPermission

from .models import LoginHistory, User
from .serializers import (
    EmailVerificationSerializer,
    LoginHistorySerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
    UserCreateUpdateSerializer,
    UserSerializer,
)

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_MINUTES = 15


def _get_client_ip(request) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        verify_url = f"{settings.FRONTEND_URL}/verify-email?token={user.email_verification_token}"
        send_mail(
            subject="Verify your E-Commerce Analytics account",
            message=f"Welcome {user.full_name}! Verify your email: {verify_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=True,
        )
        log_audit_event(
            business=user.business,
            actor=user,
            action="auth.registered",
            resource_type="User",
            resource_id=str(user.id),
            metadata={"email": user.email},
            request=request,
        )
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower().strip()
        password = serializer.validated_data["password"]
        ip = _get_client_ip(request)
        ua = str(request.META.get("HTTP_USER_AGENT", ""))[:512]

        existing_user = User.objects.filter(email=email).first()
        if existing_user and existing_user.is_locked:
            LoginHistory.objects.create(
                user=existing_user,
                email_attempted=email,
                success=False,
                ip_address=ip,
                user_agent=ua,
                failure_reason="account_locked",
            )
            return Response(
                {"detail": "Account temporarily locked due to repeated failed login attempts."},
                status=status.HTTP_423_LOCKED,
            )

        user = authenticate(request, username=email, password=password)
        if user is None:
            if existing_user:
                existing_user.failed_login_attempts += 1
                if existing_user.failed_login_attempts >= MAX_FAILED_ATTEMPTS:
                    existing_user.locked_until = timezone.now() + timedelta(minutes=LOCKOUT_MINUTES)
                existing_user.save(update_fields=["failed_login_attempts", "locked_until"])
            LoginHistory.objects.create(
                user=existing_user,
                email_attempted=email,
                success=False,
                ip_address=ip,
                user_agent=ua,
                failure_reason="invalid_credentials",
            )
            log_audit_event(
                business=existing_user.business if existing_user else None,
                actor=existing_user,
                action="auth.login_failed",
                resource_type="User",
                resource_id=str(existing_user.id) if existing_user else "",
                metadata={"email": email},
                request=request,
            )
            return Response({"detail": "Invalid email or password."}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.is_active:
            return Response({"detail": "User account is deactivated."}, status=status.HTTP_403_FORBIDDEN)

        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_login_ip = ip
        user.last_login = timezone.now()
        user.save(update_fields=["failed_login_attempts", "locked_until", "last_login_ip", "last_login"])

        LoginHistory.objects.create(
            user=user,
            email_attempted=email,
            success=True,
            ip_address=ip,
            user_agent=ua,
        )
        log_audit_event(
            business=user.business,
            actor=user,
            action="auth.login_success",
            resource_type="User",
            resource_id=str(user.id),
            request=request,
        )

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            }
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                return Response({"detail": "Invalid refresh token."}, status=status.HTTP_400_BAD_REQUEST)
        log_audit_event(
            business=request.user.business,
            actor=request.user,
            action="auth.logout",
            resource_type="User",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response({"detail": "Logged out successfully."})


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        log_audit_event(
            business=request.user.business,
            actor=request.user,
            action="auth.profile_updated",
            resource_type="User",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response(UserSerializer(request.user).data)


class VerifyEmailView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = EmailVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email_verification_token=serializer.validated_data["token"]).first()
        if not user:
            return Response({"detail": "Invalid verification token."}, status=status.HTTP_400_BAD_REQUEST)
        user.is_email_verified = True
        user.save(update_fields=["is_email_verified"])
        return Response({"detail": "Email verified successfully."})


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower().strip()
        user = User.objects.filter(email=email, is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            reset_link = f"{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}"
            send_mail(
                subject="Password Reset Request",
                message=f"Reset your password using this link: {reset_link}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
        return Response({"detail": "If an account exists for that email, a reset link has been sent."})


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            uid = force_str(urlsafe_base64_decode(serializer.validated_data["uid"]))
            user = User.objects.get(pk=uid)
        except Exception:
            return Response({"detail": "Invalid reset link."}, status=status.HTTP_400_BAD_REQUEST)

        if not default_token_generator.check_token(user, serializer.validated_data["token"]):
            return Response({"detail": "Invalid or expired reset token."}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data["new_password"])
        user.failed_login_attempts = 0
        user.locked_until = None
        user.save(update_fields=["password", "failed_login_attempts", "locked_until"])
        return Response({"detail": "Password reset successful."})


class LoginHistoryListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        qs = LoginHistory.objects.filter(user=request.user)[:50]
        return Response(LoginHistorySerializer(qs, many=True).data)


class UserViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, HasPermission("users:view")]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["is_active", "is_email_verified"]
    search_fields = ["email", "full_name", "job_title"]
    ordering_fields = ["created_at", "email", "full_name"]

    def get_permissions(self):
        if self.action in (
            "create",
            "update",
            "partial_update",
            "destroy",
            "activate",
            "deactivate",
            "assign_roles",
        ):
            return [permissions.IsAuthenticated(), HasPermission("users:manage")()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return UserCreateUpdateSerializer
        return UserSerializer

    def get_queryset(self):
        user = self.request.user
        qs = User.objects.select_related("business").prefetch_related("user_roles__role")
        if user.is_super_admin:
            return qs
        return qs.filter(business=user.business)

    def _assign_roles_safely(self, actor: User, target_user: User, role_slugs: list[str]):
        roles = list(Role.objects.filter(slug__in=role_slugs))
        for role in roles:
            if role.slug == "super-admin" and not actor.is_super_admin:
                raise PermissionDenied("Only Super Admin can assign the Super Admin role.")
            if not actor.is_super_admin and role.hierarchy_level >= actor.max_hierarchy_level:
                raise PermissionDenied("Cannot assign a role at or above your own hierarchy level.")
        UserRole.objects.filter(user=target_user).delete()
        for role in roles:
            UserRole.objects.create(
                user=target_user,
                role=role,
                business=target_user.business,
                assigned_by=actor,
            )

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = UserCreateUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        role_slugs = data.pop("role_slugs", ["viewer"])
        password = data.pop("password", None)
        if not password:
            return Response(
                {"password": ["Password is required when creating a user."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        target_business = request.user.business
        user = User.objects.create_user(
            email=data["email"].lower().strip(),
            password=password,
            full_name=data["full_name"],
            business=target_business,
            phone=data.get("phone", ""),
            job_title=data.get("job_title", ""),
            timezone=data.get("timezone", "UTC"),
            is_active=data.get("is_active", True),
        )
        self._assign_roles_safely(request.user, user, role_slugs)
        log_audit_event(
            business=target_business,
            actor=request.user,
            action="users.created",
            resource_type="User",
            resource_id=str(user.id),
            metadata={"email": user.email, "roles": role_slugs},
            request=request,
        )
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        if instance.is_super_admin and not request.user.is_super_admin:
            raise PermissionDenied("Cannot modify a Super Admin account.")
        serializer = UserCreateUpdateSerializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        role_slugs = data.pop("role_slugs", None)
        password = data.pop("password", None)

        for attr, val in data.items():
            setattr(instance, attr, val)
        if password:
            instance.set_password(password)
        instance.save()

        if role_slugs is not None:
            self._assign_roles_safely(request.user, instance, role_slugs)
            log_audit_event(
                business=instance.business,
                actor=request.user,
                action="rbac.user_roles_updated",
                resource_type="User",
                resource_id=str(instance.id),
                metadata={"roles": role_slugs},
                request=request,
            )

        log_audit_event(
            business=instance.business,
            actor=request.user,
            action="users.updated",
            resource_type="User",
            resource_id=str(instance.id),
            request=request,
        )
        return Response(UserSerializer(instance).data)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        user = self.get_object()
        user.is_active = True
        user.failed_login_attempts = 0
        user.locked_until = None
        user.save(update_fields=["is_active", "failed_login_attempts", "locked_until"])
        log_audit_event(
            business=user.business,
            actor=request.user,
            action="users.activated",
            resource_type="User",
            resource_id=str(user.id),
            request=request,
        )
        return Response(UserSerializer(user).data)

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        if user.id == request.user.id:
            return Response(
                {"detail": "Cannot deactivate your own account."}, status=status.HTTP_400_BAD_REQUEST
            )
        if user.is_super_admin and not request.user.is_super_admin:
            raise PermissionDenied("Cannot deactivate a Super Admin account.")
        user.is_active = False
        user.save(update_fields=["is_active"])
        log_audit_event(
            business=user.business,
            actor=request.user,
            action="users.deactivated",
            resource_type="User",
            resource_id=str(user.id),
            request=request,
        )
        return Response(UserSerializer(user).data)
