import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from django.shortcuts import render
from django.conf import settings
from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from scipy.cluster.hierarchy import dendrogram, linkage


def home(request):
    context = {}
    if request.method == "POST":
        try:
            uploaded_file = request.FILES.get("dataset")
            clusters = int(request.POST.get("clusters", 3))
            if not uploaded_file:
                raise ValueError("Please upload a CSV dataset.")
            if not uploaded_file.name.lower().endswith(".csv"):
                raise ValueError("Only CSV files are supported.")
            if not 2 <= clusters <= 10:
                raise ValueError("Select between 2 and 10 clusters.")
            df = pd.read_csv(uploaded_file)
            required_columns = ["Annual Income", "Spending Score"]
            for col in required_columns:
                if col not in df.columns:
                    raise ValueError(f"Missing required column: {col}")
            if len(df) < clusters:
                raise ValueError("Number of rows must be at least the cluster count.")
            X = df[required_columns].apply(pd.to_numeric, errors="coerce")
            if X.isnull().any().any():
                raise ValueError("Features must contain valid numeric values without missing data.")
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            linked = linkage(X_scaled, method="ward")
            result_dir = os.path.join(settings.BASE_DIR, "static", "results")
            os.makedirs(result_dir, exist_ok=True)
            dendrogram_path = os.path.join(result_dir, "dendrogram.png")
            plt.figure(figsize=(12, 6))
            dendrogram(linked)
            plt.title("Hierarchical Clustering Dendrogram")
            plt.xlabel("Customer Index")
            plt.ylabel("Euclidean Distance")
            plt.tight_layout()
            plt.savefig(dendrogram_path)
            plt.close()
            model = AgglomerativeClustering(n_clusters=clusters, linkage="ward")
            df["Cluster"] = model.fit_predict(X_scaled)
            cluster_path = os.path.join(result_dir, "clusters.png")
            plt.figure(figsize=(9, 6))
            for cluster_id in sorted(df["Cluster"].unique()):
                cluster_data = df[df["Cluster"] == cluster_id]
                plt.scatter(
                    cluster_data["Annual Income"],
                    cluster_data["Spending Score"],
                    label=f"Cluster {cluster_id}",
                )
            plt.title("Customer Segmentation")
            plt.xlabel("Annual Income")
            plt.ylabel("Spending Score")
            plt.legend()
            plt.tight_layout()
            plt.savefig(cluster_path)
            plt.close()
            context["columns"] = df.columns.tolist()
            context["records"] = df.head(100).values.tolist()
            context["total_customers"] = len(df)
            context["total_clusters"] = clusters
            context["cluster_counts"] = df["Cluster"].value_counts().sort_index().to_dict()
            context["success"] = True
        except Exception as e:
            context["error"] = str(e)
    return render(request, "index.html", context)
