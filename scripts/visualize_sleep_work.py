import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

# Set up paths
DATA_DIR = 'data/cleaned'
FIGURES_DIR = 'outputs/figures'

# Load data
df_full = pd.read_csv(os.path.join(DATA_DIR, 'atus_sleep_work.csv'))
df_active = pd.read_csv(os.path.join(DATA_DIR, 'atus_sleep_work_active.csv'))

# Create figures directory if it doesn't exist
os.makedirs(FIGURES_DIR, exist_ok=True)

# Plot A: Work Hours Distribution (Full Sample)
plt.figure(figsize=(10, 6))
plt.hist(df_full['work_hours'], bins=50, edgecolor='black', alpha=0.7)
plt.xlabel('Daily Work Hours')
plt.ylabel('Frequency')
plt.title('Distribution of Daily Work Hours (Full Sample)')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(FIGURES_DIR, 'work_distribution.png'), dpi=150, bbox_inches='tight')
plt.close()

# Plot B: Sleep Hours Distribution (Active Workers Only)
plt.figure(figsize=(10, 6))
plt.hist(df_active['sleep_hours'], bins=30, edgecolor='black', alpha=0.7)
plt.xlabel('Daily Sleep Hours')
plt.ylabel('Frequency')
plt.title('Distribution of Sleep Hours (Workers Only)')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(FIGURES_DIR, 'sleep_distribution_workers.png'), dpi=150, bbox_inches='tight')
plt.close()

# Plot C: Scatter Plot (Active Workers)
plt.figure(figsize=(10, 6))
plt.scatter(df_active['work_hours'], df_active['sleep_hours'], alpha=0.3, s=10)
plt.xlabel('Daily Work Hours')
plt.ylabel('Daily Sleep Hours')
plt.title('Relationship Between Work and Sleep Hours')
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(FIGURES_DIR, 'sleep_vs_work_scatter.png'), dpi=150, bbox_inches='tight')
plt.close()

print("\nAll plots saved to outputs/figures/")
