# %% [markdown]
# ### Objective 13: Identify Best-Performing Publishers (K-Means Clustering)
# Composite Score = avg_rating × 0.5 + book_count × 0.25 + total_sales × 0.25

# %% [code]
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from sklearn.preprocessing import MinMaxScaler
from sklearn.cluster import KMeans

# Load data
df = pd.read_csv('output/books_cleaned.csv', low_memory=False)
df = df[df['all_time_quantity_sold'] >= 50]

# Aggregate by publisher
nxb_stats = df.groupby('publisher_vn').agg(
    avg_rating=('rating_average', 'mean'),
    book_count=('name', 'count'),
    total_sales=('all_time_quantity_sold', 'sum')
).reset_index()

# Normalize + compute composite score
scaler = MinMaxScaler()
nxb_stats[['norm_rating', 'norm_books', 'norm_sales']] = scaler.fit_transform(
    nxb_stats[['avg_rating', 'book_count', 'total_sales']]
)
nxb_stats['composite_score'] = (
    nxb_stats['norm_rating'] * 0.5 +
    nxb_stats['norm_books'] * 0.25 +
    nxb_stats['norm_sales'] * 0.25
)

# %% [code]
# K-Means Clustering
features = nxb_stats[['norm_rating', 'norm_books', 'norm_sales']].values
kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
nxb_stats['cluster'] = kmeans.fit_predict(features)

# %% [code]
# 3D + 2D Cluster Visualization
fig = plt.figure(figsize=(14, 6))

ax1 = fig.add_subplot(121, projection='3d')
colors = ['#2ecc71', '#e74c3c', '#3498db', '#f39c12', '#9b59b6']
for c in range(5):
    sub = nxb_stats[nxb_stats['cluster'] == c]
    ax1.scatter(sub['norm_rating'], sub['norm_books'], sub['norm_sales'],
                c=colors[c], label=f'Cluster {c}', alpha=0.75, s=50, edgecolors='white')
ax1.set_xlabel('Norm Rating', fontsize=10)
ax1.set_ylabel('Norm Book Count', fontsize=10)
ax1.set_zlabel('Norm Sales', fontsize=10)
ax1.set_title('3D Cluster View: Rating vs Books vs Sales')
ax1.legend(title='Cluster', fontsize=9)

ax2 = fig.add_subplot(122)
for c in range(5):
    sub = nxb_stats[nxb_stats['cluster'] == c]
    ax2.scatter(sub['book_count'], sub['composite_score'],
                c=colors[c], label=f'Cluster {c}', alpha=0.7, s=60, edgecolors='white')
ax2.set_xlabel('Book Count')
ax2.set_ylabel('Composite Score')
ax2.set_title('2D View: Book Count vs Composite Score')
ax2.legend(title='Cluster')
ax2.grid(alpha=0.3)

plt.tight_layout()
plt.show()

# Cluster distribution
fig, ax = plt.subplots(figsize=(10, 5))
counts = nxb_stats['cluster'].value_counts().sort_index()
ax.bar([f'Cluster {i}' for i in counts.index], counts.values, color=[colors[i] for i in counts.index], edgecolor='white')
ax.set_xlabel('Cluster')
ax.set_ylabel('Publisher Count')
ax.set_title('Publisher Distribution per Cluster')
for i, v in enumerate(counts.values):
    ax.text(i, v + 1, str(v), ha='center', fontsize=11)
plt.tight_layout()
plt.show()
