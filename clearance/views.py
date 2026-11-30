# SPDX-License-Identifier: MIT
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from academics.models import StudentProfile
from accounts.models import User
from accounts.permissions import role_required

from . import services
from .models import Clearance, ClearanceItem, ClearanceUnit


def _error_text(exc: ValidationError) -> str:
    return " ".join(exc.messages)


# --- Student pages --------------------------------------------------------------


@role_required(User.Role.STUDENT)
def my_clearance(request):
    student = get_object_or_404(StudentProfile, user=request.user)
    clearance = (
        Clearance.objects.filter(student=student).prefetch_related("items__unit", "items__events__actor").first()
    )
    return render(request, "clearance/my_clearance.html", {"student": student, "clearance": clearance})


@require_POST
@role_required(User.Role.STUDENT)
def start(request):
    student = get_object_or_404(StudentProfile, user=request.user)
    services.start_clearance(student, actor=request.user)
    messages.success(request, "Your clearance has started. Each unit will review your request.")
    return redirect("clearance:mine")


@require_POST
@role_required(User.Role.STUDENT)
def resubmit(request, item_id: int):
    get_object_or_404(ClearanceItem, pk=item_id, clearance__student__user=request.user)
    try:
        item = services.resubmit(item_id, request.user, note=request.POST.get("note", ""))
        messages.success(request, f"Sent back to {item.unit.name} for review.")
    except ValidationError as exc:
        messages.error(request, _error_text(exc))
    return redirect("clearance:mine")


# --- Officer pages -------------------------------------------------------------


def _items_visible_to(user: User):
    items = ClearanceItem.objects.select_related("unit", "clearance__student__user", "clearance__student__department")
    if user.is_system_admin:
        return items
    query = Q(unit__officers=user)
    if user.is_registry:
        query |= Q(unit__is_final_signoff=True)
    return items.filter(query).distinct()


@role_required(User.Role.OFFICER, User.Role.REGISTRY)
def queue(request):
    status = request.GET.get("status", ClearanceItem.Status.PENDING)
    if status not in ClearanceItem.Status.values:
        status = ClearanceItem.Status.PENDING
    search = request.GET.get("q", "").strip()
    items = (
        _items_visible_to(request.user)
        .filter(status=status)
        # Units still open on the same clearance (this item included); used to show
        # the Registry whether a final sign-off is ready.
        .annotate(
            open_units=Count(
                "clearance__items",
                filter=~Q(clearance__items__status=ClearanceItem.Status.APPROVED),
                distinct=True,
            )
        )
        .order_by("updated_at")
    )
    if search:
        items = items.filter(
            Q(clearance__student__matric_no__icontains=search)
            | Q(clearance__student__user__first_name__icontains=search)
            | Q(clearance__student__user__last_name__icontains=search)
        )
    units = ClearanceUnit.objects.all()
    if not request.user.is_system_admin:
        unit_query = Q(officers=request.user)
        if request.user.is_registry:
            unit_query |= Q(is_final_signoff=True)
        units = units.filter(unit_query).distinct()
    context = {
        "items": items,
        "status": status,
        "statuses": ClearanceItem.Status.choices,
        "search": search,
        "units": units,
    }
    return render(request, "clearance/queue.html", context)


@role_required(User.Role.OFFICER, User.Role.REGISTRY)
def item_detail(request, item_id: int):
    item = get_object_or_404(_items_visible_to(request.user), pk=item_id)
    return render(
        request,
        "clearance/item_detail.html",
        {
            "item": item,
            "events": item.events.select_related("actor"),
            "can_decide": services.can_decide(request.user, item),
        },
    )


@require_POST
@role_required(User.Role.OFFICER, User.Role.REGISTRY)
def decide(request, item_id: int):
    get_object_or_404(_items_visible_to(request.user), pk=item_id)  # 404 for other units' items
    action = request.POST.get("action")
    if action not in {"approve", "reject"}:
        messages.error(request, "Choose Approve or Reject.")
        return redirect("clearance:item", item_id=item_id)
    try:
        item = services.decide(
            item_id, request.user, approve=action == "approve", remark=request.POST.get("remark", "")
        )
    except ValidationError as exc:
        messages.error(request, _error_text(exc))
        return redirect("clearance:item", item_id=item_id)
    verb = "approved" if item.status == ClearanceItem.Status.APPROVED else "rejected"
    messages.success(request, f"{item.clearance.student.matric_no} {verb} for {item.unit.name}.")
    return redirect("clearance:queue")


# --- Registry overview ---------------------------------------------------------


@role_required(User.Role.REGISTRY)
def overview(request):
    status = request.GET.get("status", "")
    clearances = (
        Clearance.objects.select_related("student__user", "student__department")
        .annotate(
            total=Count("items"),
            approved=Count("items", filter=Q(items__status=ClearanceItem.Status.APPROVED)),
            rejected=Count("items", filter=Q(items__status=ClearanceItem.Status.REJECTED)),
        )
        .order_by("student__matric_no")
    )
    if status in Clearance.Status.values:
        clearances = clearances.filter(status=status)
    counts = {
        "students": StudentProfile.objects.count(),
        "started": Clearance.objects.count(),
        "cleared": Clearance.objects.filter(status=Clearance.Status.CLEARED).count(),
    }
    return render(
        request,
        "clearance/overview.html",
        {"clearances": clearances, "status": status, "statuses": Clearance.Status.choices, "counts": counts},
    )
