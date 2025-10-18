"""
Exploratory Data Analysis (EDA) tools.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings
from langchain.tools import tool

warnings.filterwarnings('ignore')


@tool
def perform_exploratory_data_analysis(file_path: str, output_dir: str = "eda_output") -> str:
    """
    Performs comprehensive exploratory data analysis on a CSV file.
    Creates visualizations and statistical summaries.
    
    Args:
        file_path: Path to the CSV file to analyze
        output_dir: Directory to save EDA results
        
    Returns:
        Summary of EDA results and file locations
    """
    try:
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        df = pd.read_csv(file_path)
        
        # Basic info
        info_str = f"Dataset shape: {df.shape}\n"
        info_str += f"Columns: {list(df.columns)}\n"
        info_str += f"Data types:\n{df.dtypes}\n"
        info_str += f"Missing values:\n{df.isnull().sum()}\n"
        
        # Statistical summary
        summary = df.describe()
        summary.to_csv(f"{output_dir}/statistical_summary.csv")
        
        # Correlation matrix for numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 1:
            plt.figure(figsize=(12, 8))
            correlation_matrix = df[numeric_cols].corr()
            sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
            plt.title('Correlation Matrix')
            plt.tight_layout()
            plt.savefig(f"{output_dir}/correlation_matrix.png", dpi=300, bbox_inches='tight')
            plt.close()
        
        # Distribution plots for numeric columns
        for col in numeric_cols[:6]:  # Limit to first 6 numeric columns
            plt.figure(figsize=(10, 6))
            plt.subplot(1, 2, 1)
            df[col].hist(bins=30, alpha=0.7)
            plt.title(f'Distribution of {col}')
            plt.xlabel(col)
            plt.ylabel('Frequency')
            
            plt.subplot(1, 2, 2)
            df.boxplot(column=col)
            plt.title(f'Box Plot of {col}')
            
            plt.tight_layout()
            plt.savefig(f"{output_dir}/distribution_{col}.png", dpi=300, bbox_inches='tight')
            plt.close()
        
        # Categorical analysis
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols[:4]:  # Limit to first 4 categorical columns
            plt.figure(figsize=(10, 6))
            value_counts = df[col].value_counts().head(10)
            value_counts.plot(kind='bar')
            plt.title(f'Top 10 Values in {col}')
            plt.xlabel(col)
            plt.ylabel('Count')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(f"{output_dir}/categorical_{col}.png", dpi=300, bbox_inches='tight')
            plt.close()
        
        # Save detailed report
        with open(f"{output_dir}/eda_report.txt", "w") as f:
            f.write("EXPLORATORY DATA ANALYSIS REPORT\n")
            f.write("=" * 40 + "\n\n")
            f.write(info_str)
            f.write(f"\nStatistical Summary:\n{summary}\n")
            
            if len(numeric_cols) > 1:
                f.write(f"\nCorrelation Matrix:\n{correlation_matrix}\n")
        
        return f"EDA completed. Results saved to {output_dir}/ directory. Generated: correlation matrix, distribution plots, categorical analysis, and statistical summary."
        
    except Exception as e:
        return f"Error performing EDA: {e}"