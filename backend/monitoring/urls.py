 
from django.urls import path
from .views import IngestView, LatestSnapshotView, HostsView, HistoryView
 
urlpatterns = [
    path("ingest", IngestView.as_view(), name="ingest"),
    path("latest", LatestSnapshotView.as_view(), name="latest"),
    path("hosts", HostsView.as_view(), name="hosts"),
    path("history", HistoryView.as_view(), name="history"),
]