from django.urls import path
from . import web_views

urlpatterns = [
    path("acl/", web_views.acl_page, name="acl_page"),
    path("", web_views.documents_page, name="documents_page"),
    path("<uuid:doc_id>/", web_views.document_detail_page, name="document_detail_page"),
]