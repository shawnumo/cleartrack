# SPDX-License-Identifier: MIT
from django.contrib import admin

from .models import AcademicSession, Course, Department, GradeBand, Result, StudentProfile


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "school")
    search_fields = ("code", "name")


@admin.register(AcademicSession)
class AcademicSessionAdmin(admin.ModelAdmin):
    list_display = ("name", "is_current")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "credit_units", "level", "department")
    list_filter = ("department", "level")
    search_fields = ("code", "title")


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("matric_no", "full_name", "department", "level")
    list_filter = ("department", "level")
    search_fields = ("matric_no", "user__first_name", "user__last_name")
    autocomplete_fields = ("user",)


@admin.register(GradeBand)
class GradeBandAdmin(admin.ModelAdmin):
    list_display = ("letter", "min_score", "max_score", "points", "remark")


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "session", "semester", "score", "grade", "grade_points")
    list_filter = ("session", "semester", "grade")
    search_fields = ("student__matric_no", "course__code")
    readonly_fields = ("grade", "grade_points")
    autocomplete_fields = ("student", "course")
