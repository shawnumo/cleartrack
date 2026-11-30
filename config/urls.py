# SPDX-License-Identifier: MIT
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "ClearTrack administration"
admin.site.site_title = "ClearTrack admin"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("clearance/", include("clearance.urls")),
    path("academics/", include("academics.urls")),
    path("", include("core.urls")),
]
