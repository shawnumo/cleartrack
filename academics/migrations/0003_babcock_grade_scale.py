# SPDX-License-Identifier: MIT
"""Load the default grading scale.

Source: Babcock University Academic Policies Manual 2023-2027 (voted by the
University Senate, 23 September 2025), "Grading System and Reports".
https://babcock.edu.ng/storage/media/9ee40d02-2069-4ecf-90c3-885ce5536eef.pdf

Another university can change these rows in the admin (Academics > Grade bands).
"""

from decimal import Decimal

from django.db import migrations

BABCOCK_SCALE = [
    # letter, min, max, points, remark
    ("A", "80.00", "100.00", "5.00", "Superior"),
    ("B", "60.00", "79.99", "4.00", "Above average"),
    ("C", "50.00", "59.99", "3.00", "Average"),
    ("D", "45.00", "49.99", "2.00", "Below average"),
    ("E", "40.00", "44.99", "1.00", "Pass"),
    ("F", "0.00", "39.99", "0.00", "Fail"),
]


def load_scale(apps, schema_editor):
    GradeBand = apps.get_model("academics", "GradeBand")
    for letter, low, high, points, remark in BABCOCK_SCALE:
        GradeBand.objects.update_or_create(
            letter=letter,
            defaults={
                "min_score": Decimal(low),
                "max_score": Decimal(high),
                "points": Decimal(points),
                "remark": remark,
            },
        )


def unload_scale(apps, schema_editor):
    GradeBand = apps.get_model("academics", "GradeBand")
    GradeBand.objects.filter(letter__in=[row[0] for row in BABCOCK_SCALE]).delete()


class Migration(migrations.Migration):
    dependencies = [("academics", "0002_initial")]

    operations = [migrations.RunPython(load_scale, unload_scale)]
