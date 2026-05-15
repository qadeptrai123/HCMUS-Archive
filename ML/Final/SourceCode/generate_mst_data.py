import numpy as np
import os

def generate_data(filename, num_samples=100):
    """
    Generates a text file where each line contains 6 random integers representing edge weights.
    """
    print(f"Generating {num_samples} samples to {filename}...")
    with open(filename, 'w') as f:
        for _ in range(num_samples):
            # Generate 6 random integers between 1 and 500
            weights = np.random.randint(1, 500, size=6)
            # Join them with spaces and write to file
            line = ' '.join(map(str, weights))
            f.write(line + '\n')
    print("Done.")

    # output_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mst_data.txt")
    # Simplify to just "mst_data.txt" relative to script location for consistency with mst_comparison.py
    output_file = os.path.join(os.path.dirname(__file__), "mst_data.txt")
    generate_data(output_file, num_samples=100)
