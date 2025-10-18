"""
Clustering analysis tools for customer segmentation.
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
import os
import warnings
from langchain.tools import tool

warnings.filterwarnings('ignore')


@tool  
def perform_clustering_analysis(file_path: str, n_clusters: int = 3, output_dir: str = "clustering_output") -> str:
    """
    Performs K-means clustering analysis with visualizations.
    
    Args:
        file_path: Path to CSV file with data to cluster
        n_clusters: Number of clusters to create
        output_dir: Directory to save clustering results
        
    Returns:
        Clustering analysis results and recommendations
    """
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        df = pd.read_csv(file_path)
        
        # Select numeric columns only
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) < 2:
            return "Error: Need at least 2 numeric columns for clustering."
        
        X = df[numeric_cols]
        
        # Handle missing values
        X = X.fillna(X.mean())
        
        # Scale the data
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Perform K-means clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        cluster_labels = kmeans.fit_predict(X_scaled)
        
        # Add cluster labels to original dataframe
        df_clustered = df.copy()
        df_clustered['Cluster'] = cluster_labels
        
        # Calculate cluster statistics
        cluster_stats = df_clustered.groupby('Cluster')[numeric_cols].mean()
        
        # PCA for visualization
        pca = PCA(n_components=2)
        X_pca = pca.fit_transform(X_scaled)
        
        # Create visualizations
        plt.figure(figsize=(15, 5))
        
        # PCA plot
        plt.subplot(1, 3, 1)
        scatter = plt.scatter(X_pca[:, 0], X_pca[:, 1], c=cluster_labels, cmap='viridis')
        plt.xlabel(f'PC1 ({pca.explained_variance_ratio_[0]:.2%} variance)')
        plt.ylabel(f'PC2 ({pca.explained_variance_ratio_[1]:.2%} variance)')
        plt.title('Clusters in PCA Space')
        plt.colorbar(scatter)
        
        # Cluster sizes
        plt.subplot(1, 3, 2)
        cluster_counts = pd.Series(cluster_labels).value_counts().sort_index()
        cluster_counts.plot(kind='bar')
        plt.title('Cluster Sizes')
        plt.xlabel('Cluster')
        plt.ylabel('Count')
        
        # Feature comparison across clusters
        plt.subplot(1, 3, 3)
        cluster_stats.T.plot(kind='bar')
        plt.title('Average Feature Values by Cluster')
        plt.xlabel('Features')
        plt.ylabel('Standardized Values')
        plt.xticks(rotation=45)
        plt.legend(title='Cluster')
        
        plt.tight_layout()
        plt.savefig(f"{output_dir}/clustering_analysis.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        # Save results
        df_clustered.to_csv(f"{output_dir}/clustered_data.csv", index=False)
        cluster_stats.to_csv(f"{output_dir}/cluster_statistics.csv")
        
        results = f"Clustering Analysis Complete!\n"
        results += f"Number of clusters: {n_clusters}\n"
        results += f"Total samples: {len(df)}\n"
        results += f"Features used: {list(numeric_cols)}\n"
        results += f"PCA explained variance: {pca.explained_variance_ratio_.sum():.2%}\n\n"
        results += f"Cluster Statistics:\n{cluster_stats}\n\n"
        results += f"Cluster sizes: {dict(cluster_counts)}\n"
        results += f"Results saved to {output_dir}/"
        
        return results
        
    except Exception as e:
        return f"Error performing clustering analysis: {e}"