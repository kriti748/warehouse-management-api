from django.urls import path
from . import views

urlpatterns = [

    path(
        'warehouse/locations/',
        views.warehouse_locations
    ),

    path(
        'inventory/pallets/',
        views.pallet_list
    ),

    path(
        'inventory/load/',
        views.load_product
    ),

    path(
        'inventory/unload/',
        views.unload_product
    ),

    path(
        'shuttle/',
        views.shuttle_status
    ),

    path(
        'dashboard/',
        views.dashboard
    ),

    path(
        'dashboard/history/',
        views.occupancy_history
    ),
    path('users/create/', 
         views.create_user
         ),
         path('users/reset-password/', 
              views.reset_user_password
              ),

path('users/remove-access/',
      views.remove_user_access
      ),
]