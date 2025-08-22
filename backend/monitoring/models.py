from django.db import models


class Host(models.Model):
    hostname = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.hostname


class Snapshot(models.Model):
    host = models.ForeignKey(Host, on_delete=models.CASCADE, related_name="snapshots")
    created_at = models.DateTimeField(auto_now_add=True) # when stored
    agent_timestamp = models.DateTimeField(null=True, blank=True) # when captured on agent


    class Meta:
        ordering = ["-created_at"]


class Process(models.Model):
    snapshot = models.ForeignKey(Snapshot, on_delete=models.CASCADE, related_name="processes")
    pid = models.PositiveIntegerField()
    ppid = models.PositiveIntegerField(null=True)
    name = models.CharField(max_length=255)
    cpu_percent = models.FloatField(null=True)
    mem_rss = models.BigIntegerField(null=True) # bytes
    mem_percent = models.FloatField(null=True)


class Meta:
    indexes = [
    models.Index(fields=["snapshot", "pid"]),
    models.Index(fields=["snapshot", "ppid"]),
    ]