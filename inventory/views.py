from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from django.contrib.auth import get_user_model
from django.utils import timezone

from datetime import timedelta

from .permissions import IsAdminOrTechnician, IsAdminOrAuditor
from .models import (
    Pallet,
    Shuttle,
    OccupancyHistory,
    WAREHOUSE_LOCATIONS
)

User = get_user_model()


# 1. Warehouse Locations API
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def warehouse_locations(request):

    occupied = list(
        Pallet.objects.values_list('location', flat=True)
    )

    locations = []

    for code, name in WAREHOUSE_LOCATIONS:
        locations.append({
            'location': code,
            'status': 'OCCUPIED' if code in occupied else 'FREE'
        })

    return Response({
        'total_locations': len(locations),
        'occupied': len(occupied),
        'free': len(locations) - len(occupied),
        'locations': locations
    })


# 2. Pallet List API
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pallet_list(request):

    pallets = Pallet.objects.all().order_by('-loaded_at')

    data = []

    for pallet in pallets:
        data.append({
            'id': pallet.id,
            'pallet_number': pallet.pallet_number,
            'barcode': pallet.barcode,
            'item_name': pallet.item_name,
            'quantity': pallet.quantity,
            'location': pallet.location,
            'loaded_at': pallet.loaded_at,
            'loaded_by': pallet.loaded_by.username if pallet.loaded_by else None
        })

    return Response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrTechnician])
def load_product(request):

    data = request.data

    required = ['pallet_number', 'barcode', 'item_name', 'quantity', 'location']

    for field in required:
        if field not in data:
            return Response(
                {'error': f'{field} is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

    try:
        quantity = int(data['quantity'])
    except (ValueError, TypeError):
        return Response(
            {'error': 'Quantity must be a valid number'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if quantity <= 0:
        return Response(
            {'error': 'Quantity must be greater than zero'},
            status=status.HTTP_400_BAD_REQUEST
        )

    valid_locations = [code for code, name in WAREHOUSE_LOCATIONS]

    if data['location'] not in valid_locations:
        return Response(
            {'error': 'Invalid warehouse location'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if Pallet.objects.filter(location=data['location']).exists():
        return Response(
            {'error': 'Location already occupied'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        pallet = Pallet.objects.create(
            pallet_number=data['pallet_number'],
            barcode=data['barcode'],
            item_name=data['item_name'],
            quantity=quantity,
            location=data['location'],
            loaded_by=request.user
        )

        return Response({
            'message': 'Product loaded successfully',
            'pallet_number': pallet.pallet_number,
            'location': pallet.location
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )

# 4. Unload Product API
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrTechnician])
def unload_product(request):

    pallet_number = request.data.get('pallet_number')

    if not pallet_number:
        return Response(
            {'error': 'Pallet number is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        pallet = Pallet.objects.get(
            pallet_number=pallet_number
        )

        pallet.delete()

        return Response({
            'message': 'Product unloaded successfully'
        })

    except Pallet.DoesNotExist:
        return Response(
            {'error': 'Pallet not found'},
            status=status.HTTP_404_NOT_FOUND
        )


# 5. Shuttle Status API
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def shuttle_status(request):

    shuttles = Shuttle.objects.all()

    data = []

    for shuttle in shuttles:
        data.append({
            'shuttle_id': shuttle.shuttle_id,
            'status': shuttle.status,
            'battery_percentage': shuttle.battery_percentage,
            'updated_at': shuttle.updated_at
        })

    return Response(data)


# 6. Dashboard API
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrAuditor])
def dashboard(request):

    total = len(WAREHOUSE_LOCATIONS)
    occupied = Pallet.objects.count()
    free = total - occupied

    today = timezone.localdate()

    OccupancyHistory.objects.update_or_create(
        date=today,
        defaults={
            'occupied_count': occupied,
            'free_count': free
        }
    )

    return Response({
        'total_locations': total,
        'occupied_locations': occupied,
        'free_locations': free,
        'occupancy_percentage': round(
            (occupied / total) * 100, 2
        ) if total else 0
    })


# 7. Occupancy History API
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrAuditor])
def occupancy_history(request):

    today = timezone.localdate()
    last_seven_days = today - timedelta(days=6)

    history = OccupancyHistory.objects.filter(
        date__range=[last_seven_days, today]
    ).order_by('date')

    data = []

    for record in history:
        data.append({
            'date': record.date,
            'occupied_count': record.occupied_count,
            'free_count': record.free_count
        })

    return Response(data)


# 8. Create User API
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_user(request):

    if not (
        request.user.is_superuser or
        getattr(request.user, 'role', None) == 'ADMIN'
    ):
        return Response(
            {'error': 'Only admin can create users'},
            status=status.HTTP_403_FORBIDDEN
        )

    username = request.data.get('username')
    password = request.data.get('password')
    role = request.data.get('role')

    if not username or not password or not role:
        return Response(
            {'error': 'All fields are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if role not in [ 'AUDITOR', 'TECHNICIAN']:
        return Response(
            {'error': 'Invalid role'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {'error': 'Username already exists'},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = User.objects.create_user(
        username=username,
        password=password,
        role=role
    )

    return Response({
        'message': 'User created successfully',
        'username': user.username,
        'role': user.role
    }, status=status.HTTP_201_CREATED)
# 9. Reset User Password API
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reset_user_password(request):

    if not (
        request.user.is_superuser or
        getattr(request.user, 'role', None) == 'ADMIN'
    ):
        return Response(
            {'error': 'Only admin can reset passwords'},
            status=status.HTTP_403_FORBIDDEN
        )

    username = request.data.get('username')
    new_password = request.data.get('new_password')

    if not username or not new_password:
        return Response(
            {'error': 'Username and new password are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(username=username)
        user.set_password(new_password)
        user.save()

        return Response({
            'message': 'Password reset successfully',
            'username': user.username
        })

    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def remove_user_access(request):

    if not (
        request.user.is_superuser or
        getattr(request.user, 'role', None) == 'ADMIN'
    ):
        return Response(
            {'error': 'Only admin can remove user access'},
            status=status.HTTP_403_FORBIDDEN
        )

    username = request.data.get('username')

    if not username:
        return Response(
            {'error': 'Username is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(username=username)

        if user.is_superuser:
            return Response(
                {'error': 'Cannot deactivate superuser'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if user == request.user:
            return Response(
                {'error': 'You cannot deactivate your own account'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.is_active = False
        user.save()

        from rest_framework.authtoken.models import Token
        Token.objects.filter(user=user).delete()

        return Response({
            'message': 'User access removed successfully',
            'username': user.username
        }, status=status.HTTP_200_OK)

    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )