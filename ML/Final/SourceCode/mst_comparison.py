import numpy as np
import time
import tracemalloc
import matplotlib.pyplot as plt
import os
import sys

# Add current directory to path to find Kruskal.py if needed, 
# though usually it's in the same dir.
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


from Kruskal import KruskalMST
from MST_NN import MST_NN

def main():
    N_TESTS = 100
    
    # Metrics
    kruskal_times = []
    mst_nn_times = []
    
    # Instantiate MST_NN
    mst_nn = MST_NN()
    
    input_indices = [(0, 3), (1, 3), (2, 3), (0, 2), (1, 2), (0, 1)] # Mapping from MST-NN.py logic
    
    import gc
    
    # --- Warmup Phase ---
    print("Warming up (20 iterations)...")
    for _ in range(20):
        X_warm = np.random.randint(1, 500, size=6)
        # Kruskal
        g = KruskalMST(4)
        for i, weight in enumerate(X_warm):
            u, v = input_indices[i]
            g.add_edge(u, v, weight)
        g.run_kruskal()
        # MST-NN
        mst_nn.run_mst(X_warm)
    print("Warmup complete.")

    print(f"Running {N_TESTS} tests...")
    
    # 1. Read input data from mst_data.txt
    print("Reading test data from mst_data.txt...")
    test_inputs = []
    
    # Relative path for data file - assuming it's in the same directory as this script
    data_file = "mst_data.txt" 
    
    # If the script is run from a different directory, we might need absolute path relative to script location
    # But user asked for relative paths. Let's try simple relative first, or relative to script dir if safer.
    # The user said "update all hard code file path to relative path".
    # I will stick to os.path.join(os.path.dirname(__file__), 'mst_data.txt') for reading input 
    # because that's robust "relative to script". 
    # For OUTPUTS (plots), the user specifically set output_dir = "./" in step 42.
    
    data_file = os.path.join(os.path.dirname(__file__), "mst_data.txt")
    
    if not os.path.exists(data_file):
        print(f"Error: {data_file} not found. Please run generate_mst_data.py first.")
        # Fallback to try just "mst_data.txt" in CWD if not found relative to script
        if os.path.exists("mst_data.txt"):
             data_file = "mst_data.txt"
        else:
             return

    with open(data_file, 'r') as f:
        for line in f:
            if line.strip():
                test_inputs.append(np.array([int(x) for x in line.strip().split()]))
    
    if len(test_inputs) != N_TESTS:
        print(f"Warning: Number of tests in file ({len(test_inputs)}) does not match N_TESTS ({N_TESTS}). Using file count.")
        N_TESTS = len(test_inputs)
    
    # Storage for results
    kruskal_results = []
    mst_nn_results = []
    
    # --- Benchmark Kruskal ---
    print("Benchmarking Kruskal...")
    
    # Measurement Warmup
    g_warm = KruskalMST(4)
    for i, weight in enumerate(test_inputs[0]):
        u, v = input_indices[i]
        g_warm.add_edge(u, v, weight)
    g_warm.run_kruskal()
    
    for X in test_inputs:
        gc.collect() 
        
        start_time = time.perf_counter()
        
        g = KruskalMST(4)
        for i, weight in enumerate(X):
            u, v = input_indices[i]
            g.add_edge(u, v, weight)
        val = g.run_kruskal()
        
        end_time = time.perf_counter()
        
        kruskal_times.append((end_time - start_time) * 1000)
        kruskal_results.append(val)

    # --- Benchmark MST-NN ---
    print("Benchmarking MST-NN...")
    
    # Measurement Warmup
    mst_nn.run_mst(test_inputs[0])

    for X in test_inputs:
        gc.collect() 
        
        start_time = time.perf_counter()
        
        val = mst_nn.run_mst(X)
        
        end_time = time.perf_counter()
        
        mst_nn_times.append((end_time - start_time) * 1000)
        mst_nn_results.append(val)

    # Validation
    correct_matches = 0
    for k_res, nn_res in zip(kruskal_results, mst_nn_results):
        if abs(k_res - nn_res) < 1e-5:
            correct_matches += 1
            
    # Statistics
    avg_k_time = np.mean(kruskal_times)
    avg_nn_time = np.mean(mst_nn_times)
    
    print(f"Accuracy: {correct_matches}/{N_TESTS}")
    print(f"Avg Kruskal Time: {avg_k_time:.4f} ms")
    print(f"Avg MST-NN Time: {avg_nn_time:.4f} ms")
    
    # Plotting Per Test Results
    output_dir = "./"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    test_indices = range(1, N_TESTS + 1)

    # 1. Runtime Comparison Plot (Per Test) - VIETNAMESE
    plt.figure(figsize=(12, 6))
    plt.plot(test_indices, kruskal_times, label='Thời gian Kruskal', color='blue', alpha=0.7)
    plt.plot(test_indices, mst_nn_times, label='Thời gian MST-NN', color='red', alpha=0.7)
    plt.xlabel('Lần chạy thứ')
    plt.ylabel('Thời gian (ms)')
    plt.title('So sánh thời gian chạy chi tiết (100 lần thử)')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.savefig(os.path.join(output_dir, 'mst_runtime_per_test.png'))
    print(f"Runtime chart saved to {os.path.join(output_dir, 'mst_runtime_per_test.png')}")
    plt.close()

    # 2. Average Runtime Comparison - VIETNAMESE
    plt.figure(figsize=(8, 6))
    labels = ['Kruskal', 'MST-NN']
    times = [avg_k_time, avg_nn_time]
    bars = plt.bar(labels, times, color=['blue', 'red'], alpha=0.7)
    plt.ylabel('Thời gian trung bình (ms)')
    plt.title('So sánh thời gian chạy trung bình')
    
    # Add value labels on bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval, f"{yval:.4f}", ha='center', va='bottom')
        
    plt.savefig(os.path.join(output_dir, 'mst_average_time.png'))
    print(f"Average time chart saved to {os.path.join(output_dir, 'mst_average_time.png')}")
    plt.close()

if __name__ == "__main__":
    main()
