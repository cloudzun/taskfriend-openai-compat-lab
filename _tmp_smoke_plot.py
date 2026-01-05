import sys
import os
import matplotlib
matplotlib.use('Agg')

# Ensure path for importing the plotting helper
sys.path.append(os.path.join(os.getcwd(), 'LLM-Engineer-Course', 'functions'))
from metric_barchart import plot_metric_comparison

# Smoke test data
scores = {
    "Perfect Retrieval\n(4/4 claims)": 0.95,
    "Partial Retrieval\n(2/4 claims)": 0.52,
    "No Relevant Retrieval\n(0/4 claims)": 0.10,
}

# Run plotting (non-interactive backend)
plot_metric_comparison(scores, title="Context Recall Score vs. Retrieved Information Quality", ylabel="Context Recall Score")

print("SMOKE_TEST_PASSED")
