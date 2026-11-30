# SPDX-License-Identifier: MIT
from django.contrib import admin

from .models import Clearance, ClearanceEvent, ClearanceItem, ClearanceUnit


@admin.register(ClearanceUnit)
class ClearanceUnitAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "order", "is_active", "is_final_signoff")
    list_editable = ("order", "is_active")
    filter_horizontal = ("officers",)
    prepopulated_fields = {"code": ("name",)}


class ClearanceItemInline(admin.TabularInline):
    model = ClearanceItem
    extra = 0
    fields = ("unit", "status", "remark", "decided_by", "decided_at")
    readonly_fields = fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Clearance)
class ClearanceAdmin(admin.ModelAdmin):
    list_display = ("student", "status", "started_at", "completed_at")
    list_filter = ("status",)
    search_fields = ("student__matric_no",)
    inlines = [ClearanceItemInline]
    readonly_fields = ("student", "status", "started_at", "completed_at")


@admin.register(ClearanceEvent)
class ClearanceEventAdmin(admin.ModelAdmin):
    """The audit trail is read-only, even for admins."""

    list_display = ("created_at", "item", "action", "actor")
    list_filter = ("action",)
    search_fields = ("item__clearance__student__matric_no",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
