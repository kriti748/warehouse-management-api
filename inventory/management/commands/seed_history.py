from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from inventory.models import OccupancyHistory, Pallet


class Command(BaseCommand):

    help = "Create seven days sample occupancy history"

    def handle(self, *args, **kwargs):

        today = timezone.localdate()

        for i in range(6, -1, -1):

            date = today - timedelta(days=i)

            occupied = Pallet.objects.count()
            free = 24 - occupied

            OccupancyHistory.objects.update_or_create(
                date=date,
                defaults={
                    'occupied_count': occupied,
                    'free_count': free
                }
            )

        self.stdout.write(
            self.style.SUCCESS(
                'Seven days history created successfully!'
            )
        )