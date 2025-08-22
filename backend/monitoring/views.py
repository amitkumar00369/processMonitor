from django.utils.dateparse import parse_datetime
from django.utils.timezone import now
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Host, Snapshot, Process
from .serializers import IngestSerializer, SnapshotOutSerializer, HostSerializer
from .auth import HasAPIKey
 
class IngestView(APIView):
    permission_classes = [HasAPIKey]
 
    def post(self, request):
        ser = IngestSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        hostname = ser.validated_data["hostname"].strip()
        host, _ = Host.objects.get_or_create(hostname=hostname)
        agent_ts = ser.validated_data.get("captured_at")
        if isinstance(agent_ts, str):
            agent_ts = parse_datetime(agent_ts)
        snap = Snapshot.objects.create(host=host, agent_timestamp=agent_ts)
 
        processes = [
            Process(
                snapshot=snap,
                pid=p["pid"],
                ppid=p.get("ppid"),
                name=p.get("name", ""),
                cpu_percent=p.get("cpu_percent"),
                mem_rss=p.get("mem_rss"),
                mem_percent=p.get("mem_percent"),
            )
            for p in ser.validated_data["processes"]
        ]
        Process.objects.bulk_create(processes, batch_size=1000)
 
        return Response({"status": "ok", "snapshot_id": snap.id, "created_at": snap.created_at}, status=201)
 
class HostsView(APIView):
    def get(self, request):
        hosts = Host.objects.all().order_by("hostname")
        return Response(HostSerializer(hosts, many=True).data)
 
class LatestSnapshotView(APIView):
    def get(self, request):
        hostname = request.query_params.get("hostname")
        if not hostname:
            return Response({"detail": "hostname query param required"}, status=400)
        try:
            host = Host.objects.get(hostname=hostname)
        except Host.DoesNotExist:
            return Response({"detail": "unknown hostname"}, status=404)
        snap = host.snapshots.first()  # ordered desc by created_at
        if not snap:
            return Response({"detail": "no snapshots for host"}, status=404)
        data = {
            "hostname": host.hostname,
"snapshot_id": snap.id,
            "created_at": snap.created_at,
            "agent_timestamp": snap.agent_timestamp,
            "processes": [
                {
"pid": p.pid,
                    "ppid": p.ppid,
"name": p.name,
                    "cpu_percent": p.cpu_percent,
                    "mem_rss": p.mem_rss,
                    "mem_percent": p.mem_percent,
                }
                for p in snap.processes.all()
            ],
        }
        return Response(SnapshotOutSerializer(data).data)
 
class HistoryView(APIView):
    def get(self, request):
        hostname = request.query_params.get("hostname")
        limit = int(request.query_params.get("limit", 20))
        if not hostname:
            return Response({"detail": "hostname query param required"}, status=400)
        try:
            host = Host.objects.get(hostname=hostname)
        except Host.DoesNotExist:
            return Response({"detail": "unknown hostname"}, status=404)
        snaps = host.snapshots.all()[:limit]
        payload = []
        for s in snaps:
            payload.append({
                "snapshot_id": s.id,
                "created_at": s.created_at,
                "agent_timestamp": s.agent_timestamp,
                "process_count": s.processes.count(),
            })
        return Response(payload)