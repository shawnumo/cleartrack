# SPDX-License-Identifier: MIT
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from academics.models import StudentProfile
from academics.services.gpa import build_transcript
from clearance.models import Clearance


@login_required
def dashboard(request):
    """Send each role to its home page."""
    user = request.user
    if user.is_system_admin:
        return redirect("admin:index")
    if user.is_registry:
        return redirect("clearance:overview")
    if user.is_officer:
        return redirect("clearance:queue")

    student = StudentProfile.objects.filter(user=user).select_related("department").first()
    if student is None:
        return render(request, "core/no_profile.html", status=200)
    clearance = Clearance.objects.filter(student=student).prefetch_related("items__unit").first()
    transcript = build_transcript(student)
    return render(
        request,
        "core/student_dashboard.html",
        {"student": student, "clearance": clearance, "transcript": transcript},
    )


def help_page(request):
    return render(request, "core/help.html")
