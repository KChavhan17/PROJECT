from django.urls import path
from . import views

app_name = "customers"

urlpatterns = [
    path("", views.home, name="home"),
    path("data/", views.data, name="data"),
    path("cluster/", views.cluster, name="cluster"),
    path("result/", views.result, name="result"),
    path("compare/", views.compare, name="compare"),
]