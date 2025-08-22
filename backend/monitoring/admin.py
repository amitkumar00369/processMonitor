from django.contrib import admin
from .models import Host, Snapshot, Process
 
@admin.register(Host)
class HostAdmin(admin.ModelAdmin):
    list_display = ("hostname", "created_at")
 
@admin.register(Snapshot)
class SnapshotAdmin(admin.ModelAdmin):
    list_display = ("id", "host", "created_at", "agent_timestamp")
 
@admin.register(Process)
class ProcessAdmin(admin.ModelAdmin):
    list_display = ("snapshot", "pid", "ppid", "name", "cpu_percent", "mem_rss", "mem_percent")
    list_filter = ("snapshot",)