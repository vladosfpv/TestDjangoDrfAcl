from django.shortcuts import render
from django.http import HttpResponseForbidden
from users.models import User

def documents_page(request):
    return render(request, "documents/list.html")

def document_detail_page(request, doc_id):
    return render(request, "documents/detail.html", {"doc_id": str(doc_id)})

from django.shortcuts import render

def acl_page(request):
    return render(request, "admin/acl.html")