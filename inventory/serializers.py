from rest_framework import serializers
from .models import Pallet, Shuttle, OccupancyHistory


class PalletSerializer(serializers.ModelSerializer):

    class Meta:
        model = Pallet
        fields = '__all__'


class ShuttleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Shuttle
        fields = '__all__'


class OccupancyHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model = OccupancyHistory
        fields = '__all__'