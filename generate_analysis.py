#!/usr/bin/env python3
"""
Generate comprehensive analysis and figures from experimental results
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from pathlib import Path
from scipy import stats

def load_data():
    """Load experimental results"""
    csv_path = Path("research_audit_output/experimental_results/raw_experiment_results.csv")
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} experimental records\n")
    return df

def generate_paper_table(df):
    """Generate table for research paper (100KB vectors, all mutation rates)"""
    print("=" * 70)
    print(" PAPER TABLE: 100 KB Numerical Vectors (5 Mbps + 50ms latency)")
    print("=" * 70)
    
    # Filter to 100KB vectors
    df_paper = df[df['input_description'] == 'Numerical Vectors (100 KB)']
    
    # Group by technique and mutation rate
    grouped = df_paper.groupby(['technique']).agg({
        'compression_ratio': ['mean', 'std'],
        'data_reduction_pct': 'mean',
        'encoding_time_ms': ['mean', 'std'],
        'decoding_time_ms': ['mean', 'std'],
        'total_time_ms': ['mean', 'std'],
        'reconstruction_error_mse': 'mean',
        'verified': 'all',
        'trial': 'count'
    }).round(4)
    
    # Flatten multi-level columns
    grouped.columns = ['_'.join(col).strip() for col in grouped.columns.values]
    grouped = grouped.rename(columns={'trial_count': 'n_trials'})
    
    # Save to CSV
    grouped.to_csv("research_audit_output/experimental_results/paper_table_100kb.csv")
    print("\nSaved: paper_table_100kb.csv")
    print(grouped)
    
    return grouped

def generate_mutation_rate_analysis(df):
    """Analyze impact of mutation rate on compression effectiveness"""
    print("\n" + "=" * 70)
    print(" MUTATION RATE IMPACT ANALYSIS")
    print("=" * 70)
    
    # Focus on delta-based techniques
    delta_techniques = ['delta', 'delta_zstandard', 'delta_lz4']
    
    df_delta = df[df['technique'].isin(delta_techniques) & 
                   (df['input_description'] == 'Numerical Vectors (100 KB)')]
    
    # Extract mutation rate from experiments (need to infer from results)
    # Group by technique and show range of compression ratios
    mutation_analysis = df_delta.groupby('technique').agg({
        'compression_ratio': ['min', 'mean', 'max', 'std'],
        'total_time_ms': ['min', 'mean', 'max']
    }).round(4)
    
    print("\nDelta Technique Performance Range:")
    print(mutation_analysis)
    
    return mutation_analysis

def generate_statistical_tests(df):
    """Perform t-tests comparing techniques against baseline"""
    print("\n" + "=" * 70)
    print(" STATISTICAL SIGNIFICANCE TESTS (vs Baseline)")
    print("=" * 70)
    
    # Focus on 100KB vectors
    df_test = df[df['input_description'] == 'Numerical Vectors (100 KB)']
    
    baseline_times = df_test[df_test['technique'] == 'baseline']['total_time_ms']
    
    techniques = df_test['technique'].unique()
    
    results = []
    
    for tech in techniques:
        if tech == 'baseline':
            continue
        
        tech_times = df_test[df_test['technique'] == tech]['total_time_ms']
        
        if len(tech_times) > 1:
            t_stat, p_value = stats.ttest_ind(baseline_times, tech_times)
            
            # Effect size (Cohen's d)
            mean_diff = tech_times.mean() - baseline_times.mean()
            pooled_std = np.sqrt((baseline_times.std()**2 + tech_times.std()**2) / 2)
            cohens_d = mean_diff / pooled_std if pooled_std > 0 else 0
            
            significance = "***" if p_value < 0.001 else "**" if p_value < 0.01 else "*" if p_value < 0.05 else "ns"
            
            results.append({
                'technique': tech,
                't_statistic': round(t_stat, 3),
                'p_value': round(p_value, 6),
                'cohens_d': round(cohens_d, 3),
                'significance': significance,
                'mean_time_savings_ms': round(baseline_times.mean() - tech_times.mean(), 2)
            })
    
    if len(results) > 0:
        stats_df = pd.DataFrame(results)
        stats_df = stats_df.sort_values('mean_time_savings_ms', ascending=False)
        
        print("\n" + stats_df.to_string(index=False))
        
        stats_df.to_csv("research_audit_output/experimental_results/statistical_tests.csv", index=False)
        print("\nSaved: statistical_tests.csv")
    else:
        print("\nNo statistical tests performed (insufficient data)")
        stats_df = pd.DataFrame()
    
    return stats_df

def generate_figures(df):
    """Generate all figures for paper"""
    print("\n" + "=" * 70)
    print(" GENERATING FIGURES")
    print("=" * 70)
    
    # Filter to 100KB vectors for main figures
    df_fig = df[df['input_description'] == 'Numerical Vectors (100 KB)']
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('CloudArena Compression Performance Analysis', fontsize=16, y=1.00)
    
    # Figure 1: Compression Ratio by Technique (Box Plot)
    ax = axes[0, 0]
    technique_order = df_fig.groupby('technique')['compression_ratio'].mean().sort_values(ascending=False).index
    bp = df_fig.boxplot(column='compression_ratio', by='technique', ax=ax, 
                         positions=range(len(technique_order)), showfliers=False)
    ax.set_xticks(range(len(technique_order)))
    ax.set_xticklabels(technique_order, rotation=45, ha='right')
    ax.set_ylabel('Compression Ratio')
    ax.set_title('Compression Ratio by Technique')
    ax.set_yscale('log')
    ax.get_figure().suptitle('')  # Remove automatic title
    ax.grid(True, alpha=0.3)
    
    # Figure 2: Total Time by Technique (Box Plot)
    ax = axes[0, 1]
    time_order = df_fig.groupby('technique')['total_time_ms'].mean().sort_values().index
    df_fig.boxplot(column='total_time_ms', by='technique', ax=ax,
                   positions=range(len(time_order)), showfliers=False)
    ax.set_xticks(range(len(time_order)))
    ax.set_xticklabels(time_order, rotation=45, ha='right')
    ax.set_ylabel('Total Time (ms)')
    ax.set_title('Total Processing Time by Technique')
    ax.get_figure().suptitle('')
    ax.grid(True, alpha=0.3)
    
    # Figure 3: Compression Ratio vs Total Time (Scatter)
    ax = axes[1, 0]
    summary = df_fig.groupby('technique').agg({
        'compression_ratio': 'mean',
        'total_time_ms': 'mean'
    }).reset_index()
    
    ax.scatter(summary['compression_ratio'], summary['total_time_ms'], s=100, alpha=0.6)
    for idx, row in summary.iterrows():
        ax.annotate(row['technique'], 
                   (row['compression_ratio'], row['total_time_ms']),
                   xytext=(5, 5), textcoords='offset points', fontsize=8)
    ax.set_xlabel('Compression Ratio')
    ax.set_ylabel('Total Time (ms)')
    ax.set_title('Compression Ratio vs Processing Time')
    ax.set_xscale('log')
    ax.grid(True, alpha=0.3)
    
    # Figure 4: Time Breakdown Stacked Bar
    ax = axes[1, 1]
    time_cols = ['decision_time_ms', 'encoding_time_ms', 'transfer_time_ms', 'decoding_time_ms']
    stacked_data = df_fig.groupby('technique')[time_cols].mean()
    stacked_data = stacked_data.loc[time_order]
    
    stacked_data.plot(kind='bar', stacked=True, ax=ax, 
                      color=['#ff9999', '#66b3ff', '#99ff99', '#ffcc99'])
    ax.set_xlabel('Technique')
    ax.set_ylabel('Time (ms)')
    ax.set_title('Time Breakdown by Stage')
    ax.legend(title='Stage', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    fig_path = "research_audit_output/experimental_results/figures/main_figures.png"
    plt.savefig(fig_path, dpi=300, bbox_inches='tight')
    print(f"  > Saved: {fig_path}")
    
    plt.close()
    
    # Additional figure: Payload size impact
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    
    # Group by technique and payload size
    size_analysis = df[df['technique'].isin(['baseline', 'delta_zstandard', 'quant_zstandard', 'zstandard'])].groupby(['technique', 'input_description'])['total_time_ms'].mean().unstack()
    
    size_analysis.T.plot(kind='bar', ax=ax2)
    ax2.set_xlabel('Payload Type and Size')
    ax2.set_ylabel('Total Time (ms)')
    ax2.set_title('Processing Time vs Payload Size')
    ax2.legend(title='Technique', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax2.set_xticklabels(ax2.get_xticklabels(), rotation=45, ha='right')
    ax2.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    fig2_path = "research_audit_output/experimental_results/figures/payload_size_impact.png"
    plt.savefig(fig2_path, dpi=300, bbox_inches='tight')
    print(f"  > Saved: {fig2_path}")
    
    plt.close()

def main():
    df = load_data()
    
    # Generate analysis
    paper_table = generate_paper_table(df)
    mutation_analysis = generate_mutation_rate_analysis(df)
    stats_results = generate_statistical_tests(df)
    
    # Generate figures
    generate_figures(df)
    
    print("\n" + "=" * 70)
    print(" ANALYSIS COMPLETE")
    print("=" * 70)
    print("\nGenerated files:")
    print("  - paper_table_100kb.csv")
    print("  - statistical_tests.csv")
    print("  - figures/main_figures.png")
    print("  - figures/payload_size_impact.png")

if __name__ == "__main__":
    main()
