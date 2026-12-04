from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


# Warehouse storage locations (A1 is the transfer point)
WAREHOUSE_LOCATIONS = [
    (f"{column}{row}", f"{column}{row}")
    for column in "ABCDE"
    for row in range(1, 6)
    if not (column == "A" and row == 1)
]


class Pallet(models.Model):

    pallet_number = models.CharField(
        max_length=50,
        unique=True
    )

    barcode = models.CharField(
        max_length=100,
        unique=True
    )

    item_name = models.CharField(
        max_length=200
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    location = models.CharField(
        max_length=2,
        choices=WAREHOUSE_LOCATIONS,
        unique=True
    )

    loaded_at = models.DateTimeField(
        auto_now_add=True
    )

    loaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.pallet_number} - {self.location}"


class Shuttle(models.Model):

    STATUS_CHOICES = [
        ('IDLE', 'Idle'),
        ('MOVING', 'Moving'),
        ('MAINTENANCE', 'Maintenance'),
    ]

    shuttle_id = models.CharField(
        max_length=50,
        unique=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='IDLE'
    )

    battery_percentage = models.PositiveSmallIntegerField(
        default=100,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.shuttle_id


class OccupancyHistory(models.Model):

    date = models.DateField(
        unique=True
    )

    occupied_count = models.PositiveIntegerField(
        default=0
    )

    free_count = models.PositiveIntegerField(
        default=24
    )

    def __str__(self):
        return f"Warehouse Occupancy - {self.date}"