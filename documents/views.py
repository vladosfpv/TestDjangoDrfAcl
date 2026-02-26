from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from .models import Document, DocumentPermission
from .serializers import DocumentSerializer, DocumentPermissionSerializer
from .permissions import DocumentAccessPermission, IsAdminRole

class DocumentViewSet(ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated, DocumentAccessPermission]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class DocumentPermissionViewSet(ModelViewSet):
    serializer_class = DocumentPermissionSerializer
    permission_classes = [IsAdminRole]

    def get_queryset(self):
        qs = DocumentPermission.objects.select_related("document", "user")

        doc_id = self.request.GET.get("document")
        user_id = self.request.GET.get("user")

        if doc_id:
            qs = qs.filter(document_id=doc_id)
        if user_id:
            qs = qs.filter(user_id=user_id)

        return qs