from rest_framework import serializers
from .models import Document, DocumentPermission


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ["id", "title", "content", "owner", "created_at", "updated_at"]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]


class DocumentPermissionSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = DocumentPermission
        fields = [
            "id",
            "document",
            "user",
            "user_email",
            "can_read",
            "can_update",
            "can_delete",
            "created_at",
        ]
        read_only_fields = ["id", "created_at", "user_email"]

    def validate(self, attrs):
        inst = getattr(self, "instance", None)

        can_read = attrs.get("can_read", inst.can_read if inst else False)
        can_update = attrs.get("can_update", inst.can_update if inst else False)
        can_delete = attrs.get("can_delete", inst.can_delete if inst else False)

        if can_update or can_delete:
            can_read = True

        attrs["can_read"] = can_read
        attrs["can_update"] = can_update
        attrs["can_delete"] = can_delete
        return attrs