import base64
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from django.conf import settings
from django.shortcuts import render
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


def _load_dataset():
    csv_path = Path(settings.BASE_DIR) / "customers.csv"
    return pd.read_csv(csv_path)


def _scale_features(df):
    scaler = StandardScaler()
    scaled = scaler.fit_transform(df[["Annual Income", "Spending Score"]])
    return scaler, scaled


def _fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def _elbow_base64(scaled):
    inertias = []
    ks = list(range(2, 9))
    for k in ks:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        km.fit(scaled)
        inertias.append(km.inertia_)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(ks, inertias, marker="o")
    ax.set_title("Elbow Method (K-Means)")
    ax.set_xlabel("Number of Clusters (k)")
    ax.set_ylabel("Inertia")
    return _fig_to_base64(fig)


def _dendrogram_base64(scaled):
    linked = linkage(scaled, method="ward")
    fig, ax = plt.subplots(figsize=(8, 4))
    dendrogram(linked, ax=ax, truncate_mode="lastp", p=20)
    ax.set_title("Hierarchical Dendrogram (Ward)")
    ax.set_xlabel("Cluster Size / Sample Index")
    ax.set_ylabel("Distance")
    return _fig_to_base64(fig)


def _scatter_base64(df, labels, title, centers_orig=None):
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    scatter = ax.scatter(
        df["Annual Income"],
        df["Spending Score"],
        c=labels,
        cmap="tab10",
        s=36,
    )
    if centers_orig is not None:
        ax.scatter(
            centers_orig[:, 0],
            centers_orig[:, 1],
            c="red",
            marker="X",
            s=140,
            label="Centroids",
        )
        ax.legend()
    ax.set_title(title)
    ax.set_xlabel("Annual Income")
    ax.set_ylabel("Spending Score")
    fig.colorbar(scatter, ax=ax, label="Cluster")
    return _fig_to_base64(fig)


def _label_clusters(df, labels):
    income_mid = df["Annual Income"].median()
    spending_mid = df["Spending Score"].median()
    label_map = {}

    for c in sorted(np.unique(labels)):
        sub = df[labels == c]
        inc_avg = sub["Annual Income"].mean()
        spd_avg = sub["Spending Score"].mean()
        inc_word = "High income" if inc_avg >= income_mid else "Low income"
        spd_word = "high spending" if spd_avg >= spending_mid else "low spending"
        label_map[int(c)] = f"{inc_word}, {spd_word}"

    return label_map


def _run_clustering(df, scaled, scaler, algorithm, n_clusters):
    if algorithm == "hierarchical":
        model = AgglomerativeClustering(n_clusters=n_clusters, linkage="ward")
        labels = model.fit_predict(scaled)
        centers_orig = None
        title = f"Hierarchical Clustering (k={n_clusters})"
    else:
        algorithm = "kmeans"
        model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = model.fit_predict(scaled)
        centers_orig = scaler.inverse_transform(model.cluster_centers_)
        title = f"K-Means Clustering (k={n_clusters})"

    score = float(silhouette_score(scaled, labels))
    label_map = _label_clusters(df, labels)

    work = df.copy()
    work["Cluster"] = labels
    work["Segment"] = work["Cluster"].map(label_map)

    summaries = []
    grouped_customers = []
    for c in sorted(np.unique(labels)):
        sub = work[work["Cluster"] == c]
        summaries.append({
            "cluster": int(c),
            "segment": label_map[int(c)],
            "count": int(len(sub)),
            "avg_income": round(float(sub["Annual Income"].mean()), 2),
            "avg_spending": round(float(sub["Spending Score"].mean()), 2),
        })
        grouped_customers.append({
            "cluster": int(c),
            "segment": label_map[int(c)],
            "rows": [
                {
                    "customer_id": r["Customer ID"],
                    "age": r["Age"],
                    "annual_income": r["Annual Income"],
                    "spending_score": r["Spending Score"],
                }
                for _, r in sub.iterrows()
            ],
        })

    return {
        "algorithm": algorithm,
        "n_clusters": n_clusters,
        "silhouette": round(score, 4),
        "scatter_b64": _scatter_base64(df, labels, title, centers_orig),
        "summaries": summaries,
        "grouped_customers": grouped_customers,
    }


def home(request):
    return render(request, "customers/home.html")


def data(request):
    df = _load_dataset()
    preview_df = df.head(10)
    summary_df = df.describe().round(2)

    preview_rows = [
        [col] + list(row)
        for col, row in zip(preview_df.index, preview_df.itertuples(index=False, name=None))
    ]
    summary_rows = [
        [stat] + list(row)
        for stat, row in zip(summary_df.index, summary_df.itertuples(index=False, name=None))
    ]

    context = {
        "total_customers": len(df),
        "columns": list(df.columns),
        "preview_rows": preview_rows,
        "summary_columns": list(summary_df.columns),
        "summary_rows": summary_rows,
    }
    return render(request, "customers/data.html", context)


def cluster(request):
    algorithm = request.GET.get("algorithm", "kmeans")
    if algorithm not in ("kmeans", "hierarchical"):
        algorithm = "kmeans"

    try:
        n_clusters = int(request.GET.get("clusters", 5))
    except ValueError:
        n_clusters = 5
    n_clusters = max(2, min(8, n_clusters))

    context = {
        "algorithm": algorithm,
        "n_clusters": n_clusters,
        "cluster_choices": list(range(2, 9)),
    }
    return render(request, "customers/cluster.html", context)


def result(request):
    algorithm = request.GET.get("algorithm", "kmeans")
    if algorithm not in ("kmeans", "hierarchical"):
        algorithm = "kmeans"

    try:
        n_clusters = int(request.GET.get("clusters", 5))
    except ValueError:
        n_clusters = 5
    n_clusters = max(2, min(8, n_clusters))

    df = _load_dataset()
    scaler, scaled = _scale_features(df)
    res = _run_clustering(df, scaled, scaler, algorithm, n_clusters)

    context = {
        **res,
        "elbow_b64": _elbow_base64(scaled),
        "dendrogram_b64": _dendrogram_base64(scaled),
    }
    return render(request, "customers/result.html", context)


def compare(request):
    try:
        n_clusters = int(request.GET.get("clusters", 5))
    except ValueError:
        n_clusters = 5
    n_clusters = max(2, min(8, n_clusters))

    df = _load_dataset()
    scaler, scaled = _scale_features(df)

    km = _run_clustering(df, scaled, scaler, "kmeans", n_clusters)
    hc = _run_clustering(df, scaled, scaler, "hierarchical", n_clusters)

    if km["silhouette"] > hc["silhouette"]:
        better = "K-Means"
    elif hc["silhouette"] > km["silhouette"]:
        better = "Hierarchical (Ward)"
    else:
        better = "Tie"

    context = {
        "n_clusters": n_clusters,
        "cluster_choices": list(range(2, 9)),
        "kmeans": km,
        "hierarchical": hc,
        "elbow_b64": _elbow_base64(scaled),
        "dendrogram_b64": _dendrogram_base64(scaled),
        "better_model": better,
    }
    return render(request, "customers/compare.html", context)