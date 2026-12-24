# Hierarchical Clustering (Django)

Customer segmentation web application built with Django, using `StandardScaler`, SciPy (`linkage` and `dendrogram` with Ward linkage), and scikit-learn (`AgglomerativeClustering`) to group customers from uploaded CSV files.

## Repository Layout

* `UNSUPERVISED_LEARNING/hierarchical_project/README.md` — Project overview and setup notes
* `hierarchical_project/manage.py` — Django CLI entry point
* `hierarchical_project/db.sqlite3` — Local SQLite database
* `hierarchical_project/hierarchical_project/settings.py` — Template `DIRS` (`BASE_DIR / 'templates'`) and static routing (`STATICFILES_DIRS = [BASE_DIR / 'static']`)
* `hierarchical_project/hierarchical_project/urls.py` — Root URL mapping (`/` -> `views.home`, `/admin/`)
* `hierarchical_project/hierarchical_project/views.py` — CSV validation, scaling, Ward hierarchical clustering, and plot generation
* `hierarchical_project/templates/index.html` — Bootstrap upload form and results page
* `hierarchical_project/static/results/` — Generated `dendrogram.png` and `clusters.png` outputs[cite: 1, 2, 3, 4, 5, 6, 7, 10]

## CSV Requirements

* File format: `.csv` with numeric `Annual Income` and `Spending Score` columns (no missing/non-numeric values in those columns)
* Row count: at least the selected cluster count (`2` to `10`)[cite: 4, 6, 7]

## Local Setup & Run

1. Open PowerShell in `D:\Internship\miniproject\hierarchical_project\hierarchical_project` with `venv` active.
2. Run `python manage.py migrate` and `python manage.py check`.
3. Start the server with `python manage.py runserver` and open `http://127.0.0.1:8000/`.
4. Upload `customers.csv`, choose `2`–`10` clusters (default `3`), and submit.[cite: 1, 2, 3, 4, 5, 6, 7]

## Outputs & Latest Run (20 Customers, 3 Clusters)

* Counts: 20 total customers across 3 clusters — Cluster 0 (8), Cluster 1 (6), Cluster 2 (6)
* Dendrogram (`static/results/dendrogram.png`): Ward/Euclidean merges with three main colored branches and a top merge near `5.4`
* Scatter plot (`static/results/clusters.png`): Cluster 0 at higher incomes (27,000–34,000), Cluster 2 at lower incomes with high spending (72–99), Cluster 1 at lower incomes with low spending (3–40)
* Table: Up to 100 rows showing original columns plus assigned `Cluster` IDs[cite: 4, 6, 7, 8, 9]
