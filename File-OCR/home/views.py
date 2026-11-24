import io
import time
import base64

from django.contrib import messages
from django.shortcuts import render
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.views import View
from PIL import Image


import pymupdf
import torch
import numpy as np
import json
from sqlalchemy import create_engine, text
from pgvector.sqlalchemy import Vector
from sqlalchemy.orm import sessionmaker

from accounts.mixins import *
from home.services import *
from django.conf import settings
from .forms import DocumentUploadForm
from .models import UploadedFile

from transformers import CLIPProcessor, CLIPModel

# Create your views here.
class MultiFileUploadView(AdminLoginRequiredMixins, View):
    template_name = 'upload.html'

    def get(self, request):
        form = DocumentUploadForm()
        context = {"form": form}
        return render(request, self.template_name, context)

    def post(self, request):
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            # Saving the parent record.
            batch = form.save()
            files = request.FILES.getlist('files')
            total_start = time.perf_counter()
            results = []

            # print(batch.title)
            # print(batch)
            # Loop through uploaded files and save each one
            for f in files:
                uploaded_file = UploadedFile.objects.create(batch=batch, file=f)
                file_start = time.perf_counter()
                # print(uploaded_file.file.name)
                # print(uploaded_file.file.path)
                try:
                    item_count = process_and_store_pdf(
                        file_path = uploaded_file.file.path,
                        file_id=uploaded_file.id
                    )

                except Exception as ex:
                    file_time = time.perf_counter() - file_start
                    print(f"✗ Error processing {uploaded_file.file.name}: {ex}")
                    results.append({
                        "filename": uploaded_file.file.name,
                        "error": str(ex),
                        "time_taken": round(file_time, 2)
                    })
            total_time = time.perf_counter() - total_start

            # Optional: show message to user
            messages.success(
                request,
                f"Processed {len(files)} file(s) in {total_time:.2f} seconds."
            )
            request.session['upload_results'] = results
            request.session['total_time'] = round(total_time, 2)
            return redirect('home:upload_success')
        context = {"form": form}
        return render(request, self.template_name, context)

class UploadSucessView(View):
    template_name = 'success.html'
    
    def get(self, request):
        results = request.session.pop('upload_results', [])
        total_time = request.session.pop('total_time', None)
        context = {
            "results": results,
            "total_time": total_time
        }
        return render(request, self.template_name, context)