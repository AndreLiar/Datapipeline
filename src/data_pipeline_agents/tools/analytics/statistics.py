"""
Advanced statistical analysis tools.
"""

import pandas as pd
import numpy as np
from scipy import stats
from langchain.tools import tool


@tool
def advanced_statistical_analysis(file_path: str, target_column: str = None) -> str:
    """
    Performs advanced statistical analysis including hypothesis testing and confidence intervals.
    
    Args:
        file_path: Path to CSV file to analyze
        target_column: Optional target column for specific analysis
        
    Returns:
        Comprehensive statistical analysis results
    """
    try:
        df = pd.read_csv(file_path)
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        results = "ADVANCED STATISTICAL ANALYSIS\n"
        results += "=" * 40 + "\n\n"
        
        # Basic descriptive statistics
        results += "DESCRIPTIVE STATISTICS:\n"
        results += str(df[numeric_cols].describe()) + "\n\n"
        
        # Skewness and Kurtosis
        results += "DISTRIBUTION PROPERTIES:\n"
        for col in numeric_cols:
            skewness = df[col].skew()
            kurtosis = df[col].kurtosis()
            results += f"{col}:\n"
            results += f"  Skewness: {skewness:.4f} ({'right' if skewness > 0 else 'left'} skewed)\n"
            results += f"  Kurtosis: {kurtosis:.4f} ({'heavy' if kurtosis > 0 else 'light'} tailed)\n"
        
        results += "\n"
        
        # Confidence intervals for means
        results += "95% CONFIDENCE INTERVALS FOR MEANS:\n"
        
        for col in numeric_cols:
            data = df[col].dropna()
            mean = data.mean()
            std_err = data.std() / np.sqrt(len(data))
            ci = stats.t.interval(0.95, len(data)-1, loc=mean, scale=std_err)
            results += f"{col}: {mean:.4f} [{ci[0]:.4f}, {ci[1]:.4f}]\n"
        
        results += "\n"
        
        # Correlation significance testing
        if len(numeric_cols) > 1:
            results += "CORRELATION SIGNIFICANCE TESTING:\n"
            from itertools import combinations
            
            for col1, col2 in combinations(numeric_cols, 2):
                corr_coef, p_value = stats.pearsonr(df[col1].dropna(), df[col2].dropna())
                significance = "***" if p_value < 0.001 else "**" if p_value < 0.01 else "*" if p_value < 0.05 else ""
                results += f"{col1} vs {col2}: r={corr_coef:.4f}, p={p_value:.4f} {significance}\n"
        
        results += "\n"
        
        # If target column specified, perform specific tests
        if target_column and target_column in df.columns:
            results += f"TARGET VARIABLE ANALYSIS ({target_column}):\n"
            
            target_data = df[target_column].dropna()
            
            # Normality test
            shapiro_stat, shapiro_p = stats.shapiro(target_data.sample(min(5000, len(target_data))))
            results += f"Normality test (Shapiro-Wilk): W={shapiro_stat:.4f}, p={shapiro_p:.4f}\n"
            
            # One-sample t-test (testing if mean is significantly different from 0)
            t_stat, t_p = stats.ttest_1samp(target_data, 0)
            results += f"One-sample t-test (H0: mean=0): t={t_stat:.4f}, p={t_p:.4f}\n"
            
        return results
        
    except Exception as e:
        return f"Error performing statistical analysis: {e}"