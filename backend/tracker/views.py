import warnings

from pypdf import PdfReader
from pypdf.errors import PdfReadError, PdfStreamError
import mimetypes
import os

from PIL import Image, UnidentifiedImageError

from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth import authenticate
from django.db import transaction
from django.db.models import Count, Sum

from rest_framework import generics, viewsets, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import (
    User,
    Facility,
    Claim,
    ClaimDocument,
    ClaimHistory,
    Notification,
)   

from .serializers import (
    UserSerializer,
    RegisterSerializer,
    FacilitySerializer,
    DocumentSerializer,
    ClaimSerializer,
    NotificationSerializer,
)

def validate_claim_document(uploaded_file):
    allowed_types = {
        ".pdf": "PDF",
        ".jpg": "JPEG",
        ".jpeg": "JPEG",
        ".png": "PNG",
    }

    extension = os.path.splitext(uploaded_file.name)[1].lower()
    expected_format = allowed_types.get(extension)

    if not expected_format:
        raise ValidationError({
            "file": "Unsupported file type. Allowed formats: PDF, JPG, JPEG and PNG."
        })

    if uploaded_file.size > 10 * 1024 * 1024:
        raise ValidationError({
            "file": "Maximum file size is 10 MB."
        })

    is_valid = False

    try:
        uploaded_file.seek(0)

        if expected_format == "PDF":
            reader = PdfReader(uploaded_file, strict=True)

            if not reader.is_encrypted:
                is_valid = len(reader.pages) > 0

        else:
            with warnings.catch_warnings():
                warnings.simplefilter(
                    "error",
                    Image.DecompressionBombWarning
                )

                with Image.open(uploaded_file) as image:
                    if image.format == expected_format:
                        image.verify()
                        is_valid = True

    except (
        PdfReadError,
        PdfStreamError,
        UnidentifiedImageError,
        Image.DecompressionBombWarning,
        Image.DecompressionBombError,
        OSError,
        SyntaxError,
        ValueError,
    ):
        is_valid = False

    finally:
        uploaded_file.seek(0)

    if not is_valid:
        raise ValidationError({
            "file": "The file is invalid, encrypted, or does not match its extension."
        })

# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        if user.role == "officer":
            return Response(
                {
                    "detail": "Your insurance officer registration is awaiting administrator approval.",
                    "user": UserSerializer(user).data,
                },
                status=status.HTTP_201_CREATED,
            )

        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                "token": token.key,
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email", "").strip().lower()
        password = request.data.get("password", "")

        if not email or not password:
            return Response(
                {"detail": "Email and password are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = authenticate(
            request=request,
            username=email,
            password=password,
        )

        # Give officer applicants a clear response before authentication,
        # because Django's default authentication backend rejects inactive users.
        account = User.objects.filter(email=email).first()
        if account and account.check_password(password) and account.role == "officer":
            if account.officer_approval_status == "pending":
                return Response(
                    {"detail": "Your insurance officer registration is awaiting administrator approval."},
                    status=status.HTTP_403_FORBIDDEN,
                )
            if account.officer_approval_status == "rejected":
                return Response(
                    {"detail": "Your insurance officer registration was not approved. Please contact the administrator."},
                    status=status.HTTP_403_FORBIDDEN,
                )

        if user is None:
            return Response(
                {"detail": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.is_active:
            return Response(
                {"detail": "This account is inactive."},
                status=status.HTTP_403_FORBIDDEN,
            )

        token, _ = Token.objects.get_or_create(user=user)

        return Response({
            "token": token.key,
            "user": UserSerializer(user).data,
        })


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = UserSerializer(
            request.user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request.auth.delete()

        return Response({"detail": "Logged out successfully."})

class DocumentDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        document = get_object_or_404(
            ClaimDocument.objects.select_related(
                "claim",
                "claim__patient",
                "claim__facility",
            ),
            pk=pk,
        )

        claim = document.claim
        user = request.user

        # Administrators can access all claim documents.
        if user.role == "admin":
            allowed = True

        # Patients can access documents belonging to their own claims.
        elif user.role == "patient":
            allowed = claim.patient_id == user.id

        # Officers can access documents only within their assigned facility.
        elif user.role == "officer":
            allowed = (
                user.facility_id is not None
                and claim.facility_id == user.facility_id
            )

        else:
            allowed = False

        if not allowed:
            raise PermissionDenied(
                "You do not have permission to access this document."
            )

        content_type, _ = mimetypes.guess_type(document.original_name)

        response = FileResponse(
            document.file.open("rb"),
            as_attachment=True,
            filename=document.original_name,
            content_type=content_type or "application/octet-stream",
        )

        response["X-Content-Type-Options"] = "nosniff"
        response["Cache-Control"] = "private, no-store"

        return response


# --------------------------------------------------
# FACILITIES
# --------------------------------------------------

class FacilityViewSet(viewsets.ReadOnlyModelViewSet):
    # Facility names are public reference data needed by the registration form.
    permission_classes = [AllowAny]
    queryset = Facility.objects.all().order_by("name")
    serializer_class = FacilitySerializer


class DocumentDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        with transaction.atomic():
            document = get_object_or_404(
                ClaimDocument.objects.select_related("claim"),
                pk=pk,
            )

            claim = Claim.objects.select_for_update().get(
                pk=document.claim_id
            )

            user = request.user

            # Administrators can delete documents across facilities.
            if user.role == "admin":
                allowed = True

            # Patients can delete their own documents only
            # while the claim is still submitted.
            elif user.role == "patient":
                allowed = (
                    claim.patient_id == user.id
                    and claim.status == "submitted"
                )

            # Insurance officers cannot delete documents.
            else:
                allowed = False

            if not allowed:
                raise PermissionDenied(
                    "You do not have permission to delete this document."
                )

            document.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)
# --------------------------------------------------
# CLAIMS
# --------------------------------------------------

class ClaimViewSet(viewsets.ModelViewSet):
    serializer_class = ClaimSerializer
    permission_classes = [IsAuthenticated]

    # Disable ordinary PUT, PATCH and DELETE operations.
    # Claim status changes happen through the review action.
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        user = self.request.user

        queryset = (
            Claim.objects
            .select_related("patient", "facility")
            .prefetch_related("documents", "history")
            .order_by("-submitted_at")
        )

        if user.role == "admin":
            return queryset

        if user.role == "officer":
            if not user.facility_id:
                return queryset.none()

            return queryset.filter(facility_id=user.facility_id)

        if user.role == "patient":
            return queryset.filter(patient=user)

        return queryset.none()

    def perform_create(self, serializer):
        user = self.request.user

        if user.role != "patient":
            raise PermissionDenied(
                "Only patients can submit claims."
            )

        with transaction.atomic():
            claim = serializer.save(patient=user)

            ClaimHistory.objects.create(
                claim=claim,
                status=claim.status,
                note="Claim submitted",
                changed_by=user,
            )

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def review(self, request, pk=None):
        user = request.user

        if user.role not in ("officer", "admin"):
            raise PermissionDenied(
                "Only insurance officers and administrators can review claims."
            )

        if user.role == "officer" and not user.facility_id:
            raise PermissionDenied(
                "You have not been assigned to a facility."
            )

        claim = self.get_object()

        decision = request.data.get("decision")
        reason = str(request.data.get("reason", "")).strip()

        if decision not in ("under_review", "approved", "rejected"):
            raise ValidationError({
                "decision": "Choose under_review, approved or rejected."
            })

        if decision == "rejected" and not reason:
            raise ValidationError({
                "reason": "A rejection reason is required."
            })

        allowed_transitions = {
            "submitted": ["under_review"],
            "under_review": ["approved", "rejected"],
        }

        if decision not in allowed_transitions.get(claim.status, []):
            raise ValidationError({
                "decision": f"Cannot change a {claim.status} claim to {decision}."
            })

        claim.status = decision
        claim.rejection_reason = (
            reason if decision == "rejected" else ""
        )
        claim.save()

        ClaimHistory.objects.create(
            claim=claim,
            status=decision,
            note=reason,
            changed_by=user,
        )

        Notification.objects.create(
            user=claim.patient,
            title=f"Claim {claim.reference} updated",
            message=(
                f"Your claim is now {decision.replace('_', ' ')}."
            ),
        )

        return Response(ClaimSerializer(claim).data)

    @action(
        detail=True,
        methods=["post"],
        parser_classes=[MultiPartParser, FormParser],
    )
    def upload_document(self, request, pk=None):
        claim = self.get_object()
        user = request.user

        if user.role not in ("patient", "officer", "admin"):
            raise PermissionDenied("You cannot upload documents.")

        file = request.FILES.get("file")

        if not file:
            raise ValidationError({
                "file": "Please select a file."
            })

        validate_claim_document(file)

        original_name = os.path.basename(
            file.name.replace("\\", "/")
        )

        document = ClaimDocument.objects.create(
            claim=claim,
            file=file,
            original_name=original_name,
        )

        return Response(
            DocumentSerializer(
                document,
                context={"request": request},
            ).data,
            status=status.HTTP_201_CREATED,
        )

# --------------------------------------------------
# NOTIFICATIONS
# --------------------------------------------------

class NotificationList(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(
            user=self.request.user
        ).order_by("-created_at")


class NotificationReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        notification = generics.get_object_or_404(
            Notification,
            pk=pk,
            user=request.user,
        )

        notification.is_read = True
        notification.save(update_fields=["is_read"])

        return Response({
            "detail": "Notification marked as read."
        })


# --------------------------------------------------
# DASHBOARD ANALYTICS
# --------------------------------------------------

class Overview(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        queryset = Claim.objects.all()

        if user.role == "patient":
            queryset = queryset.filter(patient=user)

        elif user.role == "officer":
            if not user.facility_id:
                queryset = queryset.none()
            else:
                queryset = queryset.filter(
                    facility_id=user.facility_id
                )

        elif user.role != "admin":
            queryset = queryset.none()

        counts = {
            item["status"]: item["total"]
            for item in queryset.values("status").annotate(
                total=Count("id")
            )
        }

        total_amount = queryset.aggregate(
            total=Sum("amount")
        )["total"] or 0

        return Response({
            "total_claims": queryset.count(),

            "pending_claims": (
                counts.get("submitted", 0)
                + counts.get("under_review", 0)
            ),

            "approved_claims": counts.get("approved", 0),
            "rejected_claims": counts.get("rejected", 0),
            "total_amount": total_amount,
            "by_status": counts,
        })


class OfficerRegistrationListView(APIView):
    permission_classes = [IsAuthenticated]

    def check_admin(self, request):
        if not (
            request.user.is_authenticated
            and request.user.role == "admin"
            and request.user.is_superuser
        ):
            raise PermissionDenied(
                "Only authorized administrators can manage officer registrations."
            )

    def get(self, request):
        self.check_admin(request)

        pending = User.objects.filter(
            role="officer",
            officer_approval_status="pending",
        ).select_related("facility").order_by("date_joined")

        officers = [
            {
                "id": officer.id,
                "first_name": officer.first_name,
                "last_name": officer.last_name,
                "email": officer.email,
                "phone": officer.phone,
                "facility": officer.facility.name if officer.facility else "Not assigned",
                "district": officer.facility.district if officer.facility else "",
                "date_joined": officer.date_joined,
                "approval_status": officer.officer_approval_status,
            }
            for officer in pending
        ]

        return Response({
            "pending_officers": officers,
            "total_officers": User.objects.filter(role="officer").count(),
            "approved_officers": User.objects.filter(
                role="officer",
                officer_approval_status="approved",
            ).count(),
            "rejected_officers": User.objects.filter(
                role="officer",
                officer_approval_status="rejected",
            ).count(),
            "pending_count": len(officers),
        })


class OfficerRegistrationDecisionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk, decision):
        if not (
            request.user.role == "admin"
            and request.user.is_superuser
        ):
            raise PermissionDenied(
                "Only authorized administrators can approve or reject registrations."
            )

        if decision not in ["approve", "reject"]:
            return Response(
                {"detail": "Invalid decision."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            officer = get_object_or_404(
                User.objects.select_for_update(),
                pk=pk,
                role="officer",
            )

            if officer.officer_approval_status != "pending":
                return Response(
                    {"detail": "This registration has already been reviewed."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if decision == "approve":
                officer.officer_approval_status = "approved"
                officer.is_active = True
                title = "Officer account approved"
                message = (
                    "Your insurance officer registration has been approved. "
                    "You can now sign in to your account."
                )
            else:
                officer.officer_approval_status = "rejected"
                officer.is_active = False
                title = "Officer registration rejected"
                message = (
                    "Your insurance officer registration was not approved. "
                    "Please contact the administrator for more information."
                )

            officer.save(
                update_fields=[
                    "officer_approval_status",
                    "is_active",
                ]
            )

            Notification.objects.create(
                user=officer,
                title=title,
                message=message,
            )

        return Response({
            "detail": (
                "Officer registration approved."
                if decision == "approve"
                else "Officer registration rejected."
            ),
            "officer_id": officer.id,
            "approval_status": officer.officer_approval_status,
        })
