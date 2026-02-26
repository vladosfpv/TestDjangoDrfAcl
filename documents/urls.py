from rest_framework.routers import DefaultRouter
from .views import DocumentViewSet, DocumentPermissionViewSet

router = DefaultRouter()
router.register(r"documents", DocumentViewSet, basename="documents")
router.register(r"document-permissions", DocumentPermissionViewSet, basename="document-permissions")

urlpatterns = router.urls