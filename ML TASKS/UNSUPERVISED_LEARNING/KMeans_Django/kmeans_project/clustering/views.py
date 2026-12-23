from django.shortcuts import render

# Create your views here.
import base64
import csv
import io

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


def dashboard(request):
    context = {'result': None}
    if request.method == 'POST':
        uploaded_file = request.FILES.get('dataset')
        k = request.POST.get('clusters', 3)
        try:
            k = int(k)
            if k < 2 or k > 10:
                raise ValueError('Choose K between 2 and 10')

            if uploaded_file:
                if not uploaded_file.name.lower().endswith('.csv'):
                    raise ValueError('Upload only CSV files')
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_csv('sample_data/mall_customers.csv')

            if 'Annual Income' in df.columns and 'SpendingScore' in df.columns:
                features = df[['Annual Income', 'SpendingScore']].copy()
            else:
                numeric_df = df.select_dtypes(include='number')
                id_cols = [
                    c for c in numeric_df.columns
                    if c.strip().lower() in ['id', 'customerid', 'customer_id', 'serialno']
                ]
                numeric_df = numeric_df.drop(columns=id_cols, errors='ignore')
                if numeric_df.shape[1] < 2:
                    raise ValueError('At least two numeric features required')
                features = numeric_df.iloc[:, :2].copy()

            features = features.dropna()
            if len(features) <= k:
                raise ValueError('Valid rows must be greater than K')

            scaler = StandardScaler()
            scaled_data = scaler.fit_transform(features)

            model = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = model.fit_predict(scaled_data)

            score = silhouette_score(scaled_data, labels)

            result_df = df.loc[features.index].copy()
            result_df['Cluster'] = labels

            cluster_counts = (
                result_df['Cluster']
                .value_counts()
                .sort_index()
                .to_dict()
            )

            plt.figure(figsize=(8, 5))
            plt.scatter(
                features.iloc[:, 0],
                features.iloc[:, 1],
                c=labels,
                cmap='viridis',
                s=80,
            )
            centroids = scaler.inverse_transform(model.cluster_centers_)
            plt.scatter(
                centroids[:, 0],
                centroids[:, 1],
                color='red',
                marker='X',
                s=250,
                label='Centroids',
            )
            plt.xlabel(features.columns[0])
            plt.ylabel(features.columns[1])
            plt.title('Customer Segmentation Using K-Means')
            plt.legend()
            plt.tight_layout()

            buffer = io.BytesIO()
            plt.savefig(buffer, format='png')
            buffer.seek(0)
            image_data = base64.b64encode(buffer.getvalue()).decode('utf-8')
            plt.close()

            context['result'] = {
                'chart': image_data,
                'score': round(float(score), 4),
                'total': len(result_df),
                'clusters': k,
                'counts': cluster_counts,
                'columns': list(result_df.columns),
                'rows': result_df.head(100).round(2).to_dict(orient='records'),
            }
        except Exception as e:
            messages.error(request, str(e))

    return render(request, 'clustering/dashboard.html', context)


def download_sample(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="mall_customers.csv"'
    writer = csv.writer(response)
    writer.writerow(['CustomerID', 'Age', 'Annual Income', 'SpendingScore'])
    with open('sample_data/mall_customers.csv', 'r', encoding='utf-8') as f:
        next(f, None)
        for line in f:
            writer.writerow(line.strip().split(','))
    return response



