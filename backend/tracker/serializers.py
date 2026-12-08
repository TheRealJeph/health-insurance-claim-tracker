
from rest_framework import serializers
from .models import (
    User,
    Facility,
    Claim,
    ClaimDocument,
    ClaimHistory,
    Notification,
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "role",
            "phone",
            "facility",
            "officer_approval_status",
        ]
        read_only_fields = [
            "id",
            "email",
            "role",
            "facility",
            "officer_approval_status",
        ]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )
    role = serializers.ChoiceField(
        choices=[("patient", "Patient"), ("officer", "Insurance Officer")],
        required=True,
    )
    facility = serializers.PrimaryKeyRelatedField(
        queryset=Facility.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "phone",
            "password",
            "role",
            "facility",
        ]

    def validate(self, attrs):
        role = attrs.get("role")
        facility = attrs.get("facility")

        if role == "officer" and facility is None:
            raise serializers.ValidationError({
                "facility": "Select the healthcare facility where you work."
            })

        if role == "patient" and facility is not None:
            attrs["facility"] = None

        return attrs

    def create(self, validated_data):
        role = validated_data.pop("role")
        if role == "officer":
            return User.objects.create_user(
                role="officer",
                is_active=False,
                officer_approval_status="pending",
                **validated_data
            )

        validated_data.pop("facility", None)
        return User.objects.create_user(
            role="patient",
            is_active=True,
            officer_approval_status="not_required",
            facility=None,
            **validated_data
        )


class FacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Facility
        fields = ["id", "name", "district"]
        read_only_fields = ["id", "name", "district"]


class DocumentSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = ClaimDocument
        fields = [
            "id",
            "download_url",
            "original_name",
            "uploaded_at",
        ]
        read_only_fields = fields

    def get_download_url(self, obj):
        request = self.context.get("request")

        from django.urls import reverse

        url = reverse(
            "document-download",
            kwargs={"pk": obj.pk},
        )

        if request:
            return request.build_absolute_uri(url)

        return url


class HistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ClaimHistory
        fields = [
            "id",
            "status",
            "note",
            "changed_by_name",
            "created_at",
        ]
        read_only_fields = fields

    def get_changed_by_name(self, obj):
        if obj.changed_by:
            return obj.changed_by.get_full_name()
        return "System"


class ClaimSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(
        source="patient.get_full_name",
        read_only=True
    )

    facility_name = serializers.CharField(
        source="facility.name",
        read_only=True
    )

    documents = DocumentSerializer(
        many=True,
        read_only=True
    )

    history = HistorySerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Claim
        fields = [
            "id",
            "reference",
            "patient",
            "patient_name",
            "facility",
            "facility_name",
            "amount",
            "description",
            "status",
            "rejection_reason",
            "documents",
            "history",
            "submitted_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "reference",
            "patient",
            "status",
            "rejection_reason",
            "submitted_at",
            "updated_at",
        ]

    def validate(self, attrs):
        if self.instance:
            if "facility" in attrs:
                if attrs["facility"].id != self.instance.facility_id:
                    raise serializers.ValidationError({
                        "facility": "The facility cannot be changed after submission."
                    })

        return attrs


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            "id",
            "title",
            "message",
            "is_read",
            "created_at",
        ]
        read_only_fields = fields
