cd D:\Internship
git clone https://github.com/KChavhan17/PROJECT.git repo_tmp
cd repo_tmp

$dest = "UNSUPERVISED_LEARNING\CustomerSegmentation"
New-Item -ItemType Directory -Force -Path $dest | Out-Null

Get-ChildItem "D:\Internship\CustomerSegmentation" -Force |
  Where-Object { $_.Name -notin @("venv", "__pycache__", ".git", "db.sqlite3") } |
  Copy-Item -Destination $dest -Recurse -Force

@'
# CustomerSegmentation

Django full-stack customer segmentation app using K-Means and Hierarchical (Ward) clustering on `customers.csv` (200 records, `Annual Income` and `Spending Score`).

## Pages & Routes
- `/` (`customers:home`) — Home
- `/data/` (`customers:data`) — Dataset preview and summary statistics
- `/cluster/` (`customers:cluster`) — Algorithm and cluster count (`2`–`8`) form
- `/result/` (`customers:result`) — Scatter plot, silhouette score, elbow chart, dendrogram, segment summary, and grouped customer tables
- `/compare/` (`customers:compare`) — Side-by-side K-Means vs. Hierarchical (Ward) comparison

## Structure
- `config/` — Django project settings and root URLs
- `customers/` — `urls.py`, `views.py`, and templates (`home.html`, `data.html`, `cluster.html`, `result.html`, `compare.html`)
- `customers.csv` — Input dataset
- `manage.py` — Django entry point

## Run
```bash
python manage.py runserver