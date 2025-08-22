 
from rest_framework import serializers
from .models import Host, Snapshot, Process


class ProcessInSerializer(serializers.Serializer):
    pid = serializers.IntegerField()
    ppid = serializers.IntegerField(allow_null=True)
    name = serializers.CharField()
    cpu_percent = serializers.FloatField(required=False, allow_null=True)
    mem_rss = serializers.IntegerField(required=False, allow_null=True)
    mem_percent = serializers.FloatField(required=False, allow_null=True)


class IngestSerializer(serializers.Serializer):
    hostname = serializers.CharField()
    captured_at = serializers.DateTimeField(required=False) # agent local time
    processes = ProcessInSerializer(many=True)


class ProcessOutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Process
        fields = ("pid", "ppid", "name", "cpu_percent", "mem_rss", "mem_percent")


class SnapshotOutSerializer(serializers.Serializer):
    hostname = serializers.CharField()
    snapshot_id = serializers.IntegerField()
    created_at = serializers.DateTimeField()
    agent_timestamp = serializers.DateTimeField(allow_null=True)
    processes = ProcessOutSerializer(many=True)


class HostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Host
        fields = ("hostname", "created_at")