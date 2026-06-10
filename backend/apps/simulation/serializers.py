from rest_framework import serializers
from .models import SimulationRecord


class SimulationRecordSerializer(serializers.ModelSerializer):
    base_crisis_name = serializers.CharField(source='base_crisis.name', read_only=True)
    shock_country_name = serializers.CharField(source='shock_country.name', read_only=True)

    class Meta:
        model = SimulationRecord
        fields = [
            'id', 'base_crisis', 'base_crisis_name',
            'shock_country', 'shock_country_name',
            'input_params', 'output_result', 'propagation_path',
            'correlation_matrix', 'create_time',
        ]
