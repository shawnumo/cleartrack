# SPDX-License-Identifier: MIT
from django.urls import path

from . import views

app_name = "academics"

urlpatterns = [
    path("transcript/", views.my_transcript, name="my_transcript"),
    path("students/<int:pk>/transcript/", views.student_transcript, name="student_transcript"),
]
