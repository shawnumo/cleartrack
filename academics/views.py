# SPDX-License-Identifier: MIT
from django.conf import settings
from django.shortcuts import get_object_or_404, render

from accounts.models import User
from accounts.permissions import role_required

from .models import GradeBand, StudentProfile
from .services.gpa import build_transcript


def _render_transcript(request, student: StudentProfile):
    context = {
        "student": student,
        "transcript": build_transcript(student),
        "grade_bands": GradeBand.objects.all(),
        "institution": settings.CLEARTRACK["INSTITUTION_NAME"],
    }
    return render(request, "academics/transcript.html", context)


@role_required(User.Role.STUDENT)
def my_transcript(request):
    student = get_object_or_404(StudentProfile, user=request.user)
    return _render_transcript(request, student)


@role_required(User.Role.REGISTRY)
def student_transcript(request, pk: int):
    student = get_object_or_404(StudentProfile.objects.select_related("user", "department"), pk=pk)
    return _render_transcript(request, student)
