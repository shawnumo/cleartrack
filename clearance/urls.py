# SPDX-License-Identifier: MIT
from django.urls import path

from . import views

app_name = "clearance"

urlpatterns = [
    path("", views.my_clearance, name="mine"),
    path("start/", views.start, name="start"),
    path("items/<int:item_id>/resubmit/", views.resubmit, name="resubmit"),
    path("queue/", views.queue, name="queue"),
    path("items/<int:item_id>/", views.item_detail, name="item"),
    path("items/<int:item_id>/decide/", views.decide, name="decide"),
    path("overview/", views.overview, name="overview"),
]
