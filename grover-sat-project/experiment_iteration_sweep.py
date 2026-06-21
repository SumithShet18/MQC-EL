# experiment_iteration_sweep.py
import os
import csv
import numpy as np
import matplotlib.pyplot as plt
import sat_instances as si
from grover_solver import solve_grover

def string_to_assignment(s):
    return {i + 1: (char == '1') for i, char in enumerate(reversed(s))}

def calculate_success_probability(counts, ground_truth):
    success_shots = 0
    for s, count in counts.items():
        assignment = string_to_assignment(s)
        if any(assignment == gt for gt in ground_truth):
            success_shots += count
    return success_shots / 1024

def main():
    # Ensure results folder exists
    os.makedirs("results", exist_ok=True)
    
    instances = [
        {
            "name": "3var_1sol",
            "display_name": "3-Variable Unique Solution",
            "clauses": si.instance_3var_1sol,
            "num_vars": 3,
            "num_solutions": 1,
            "ground_truth": [{1: True, 2: False, 3: True}]
        },
        {
            "name": "4var_1sol",
            "display_name": "4-Variable Unique Solution",
            "clauses": si.instance_4var_1sol,
            "num_vars": 4,
            "num_solutions": 1,
            "ground_truth": [{1: True, 2: True, 3: True, 4: True}]
        },
        {
            "name": "5var_1sol",
            "display_name": "5-Variable Unique Solution",
            "clauses": si.instance_5var_1sol,
            "num_vars": 5,
            "num_solutions": 1,
            "ground_truth": [{1: True, 2: True, 3: True, 4: True, 5: True}]
        },
        {
            "name": "4var_multisol",
            "display_name": "4-Variable Multiple Solutions",
            "clauses": si.instance_4var_multisol,
            "num_vars": 4,
            "num_solutions": 2,
            "ground_truth": [
                {1: True, 2: True, 3: True, 4: True},
                {1: True, 2: True, 3: True, 4: False}
            ]
        }
    ]
    
    csv_file_path = "results/iteration_sweep.csv"
    
    with open(csv_file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["instance_name", "num_vars", "iterations", "success_probability"])
        
        for inst in instances:
            name = inst["name"]
            num_vars = inst["num_vars"]
            num_solutions = inst["num_solutions"]
            ground_truth = inst["ground_truth"]
            
            # Calculate optimal iterations
            opt_iterations = int(np.floor((np.pi / 4) * np.sqrt((2 ** num_vars) / num_solutions)))
            opt_iterations = max(1, opt_iterations)
            
            # Sweep from 0 to 2x optimal count
            max_sweep = 2 * opt_iterations
            iterations_range = list(range(max_sweep + 1))
            probs = []
            
            print(f"Sweeping iterations for {inst['display_name']} (Optimal: {opt_iterations}):")
            for it in iterations_range:
                # If iterations is 0, Grover circuit runs no oracle/diffuser, just H gates on variables
                if it == 0:
                    # Uniform superposition gives probability M / 2^n
                    prob = num_solutions / (2 ** num_vars)
                else:
                    counts, _ = solve_grover(inst["clauses"], num_vars, num_solutions, custom_iterations=it)
                    prob = calculate_success_probability(counts, ground_truth)
                
                probs.append(prob)
                writer.writerow([name, num_vars, it, prob])
                print(f"  Iterations: {it} -> Success Probability: {prob:.4f}")
            
            # Plot results for this instance
            plt.figure(figsize=(8, 5))
            plt.plot(iterations_range, probs, marker='o', linewidth=2, color='#1f77b4', label='Simulated')
            plt.axvline(x=opt_iterations, color='red', linestyle='--', label=f'Optimal ({opt_iterations})')
            plt.title(f"Grover Iteration Sweep: {inst['display_name']}")
            plt.xlabel("Iteration Count")
            plt.ylabel("Success Probability")
            plt.grid(True, linestyle=':', alpha=0.6)
            plt.legend()
            plt.ylim(-0.05, 1.05)
            
            plot_path = f"results/iteration_sweep_{name}.png"
            plt.savefig(plot_path, dpi=150)
            plt.close()
            print(f"  Saved plot to {plot_path}\n")

    print(f"Sweep results successfully written to {csv_file_path}")

if __name__ == "__main__":
    main()
