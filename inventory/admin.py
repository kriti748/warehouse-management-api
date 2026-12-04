from django.contrib import admin
from .models import Pallet, Shuttle, OccupancyHistory


@admin.register(Pallet)
class PalletAdmin(admin.ModelAdmin):
    list_display = (
        'pallet_number',
        'barcode',
        'item_name',
        'quantity',
        'location',
        'loaded_at',
        'loaded_by',
    )

    search_fields = ('pallet_number', 'barcode', 'item_name')
    list_filter = ('location',)


@admin.register(Shuttle)
class ShuttleAdmin(admin.ModelAdmin):
    list_display = (
        'shuttle_id',
        'status',
        'battery_percentage',
        'updated_at',
    )

    list_filter = ('status',)
    search_fields = ('shuttle_id',)


@admin.register(OccupancyHistory)
class OccupancyHistoryAdmin(admin.ModelAdmin):
    list_display = (
        'date',
        'occupied_count',
        'free_count',
    )

    list_filter = ('date',)
