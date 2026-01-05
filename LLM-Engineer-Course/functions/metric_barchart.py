#/functions/metric_barchart.py
import matplotlib.pyplot as plt

def plot_metric_comparison(scores_dict, title, ylabel, colors=None):
    """
    A reusable function to create a bar chart for comparing metric scores.
    
    Args:
        scores_dict (dict): Dictionary with labels as keys and metric scores as values.
        title (str): The title for the chart.
        ylabel (str): The label for the y-axis.
        colors (list, optional): List of colors for the bars. Defaults to a standard palette.
    """
    if colors is None:
        colors = ['#28a745', '#ffc107', '#dc3545']  # Green, Amber, Red
    
    plt.figure(figsize=(10, 6))
    # Sanitize inputs and ensure scalar linewidth to avoid rcParams issues
    x_labels = list(scores_dict.keys())
    def _to_float(x):
        try:
            # Handle lists/tuples (e.g., single-item metric lists)
            if isinstance(x, (list, tuple)):
                return float(x[0]) if len(x) > 0 else 0.0
            # Handle numpy/scalar-like objects
            if hasattr(x, 'item'):
                return float(x.item())
            return float(x)
        except Exception:
            # Fallback to zero if conversion fails
            return 0.0
    heights = [_to_float(v) for v in scores_dict.values()]
    bars = plt.bar(x_labels, heights, color=colors, linewidth=1.0)
    plt.title(title, fontsize=16, pad=20)
    plt.ylabel(ylabel, fontsize=12)
    plt.ylim(0, 1.1)
    plt.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars using sanitized numeric heights
    for bar, score in zip(bars, heights):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02, f'{float(score):.3f}', 
                 ha='center', va='bottom', fontweight='bold')
    
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.show()