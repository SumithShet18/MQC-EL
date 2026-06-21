# experiment_classical_vs_quantum.py
import os
import csv
import numpy as np
import matplotlib.pyplot as plt

def main():
    os.makedirs("results", exist_ok=True)
    
    # 1. Define the data collected from Step 2 (DPLL tries) and optimal iterations (Grover oracle calls)
    comparison_data = [
        {
            "instance_name": "3var_1sol",
            "num_vars": 3,
            "dpll_assignment_tries": 5,
            "grover_oracle_calls": 2
        },
        {
            "instance_name": "4var_1sol",
            "num_vars": 4,
            "dpll_assignment_tries": 4,
            "grover_oracle_calls": 3
        },
        {
            "instance_name": "5var_1sol",
            "num_vars": 5,
            "dpll_assignment_tries": 5,
            "grover_oracle_calls": 4
        },
        {
            "instance_name": "4var_multisol",
            "num_vars": 4,
            "dpll_assignment_tries": 4,
            "grover_oracle_calls": 2
        }
    ]
    
    csv_file_path = "results/classical_vs_quantum.csv"
    
    # Write to CSV
    with open(csv_file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["instance_name", "num_vars", "dpll_assignment_tries", "grover_oracle_calls"])
        for row in comparison_data:
            writer.writerow([
                row["instance_name"],
                row["num_vars"],
                row["dpll_assignment_tries"],
                row["grover_oracle_calls"]
            ])
            
    # 2. Generate a grouped bar chart
    labels = [f"{row['instance_name']} ({row['num_vars']}v)" for row in comparison_data]
    dpll_tries = [row["dpll_assignment_tries"] for row in comparison_data]
    grover_calls = [row["grover_oracle_calls"] for row in comparison_data]
    
    x = np.arange(len(labels))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(8, 5))
    rects1 = ax.bar(x - width/2, dpll_tries, width, label='Classical DPLL Tries', color='#e74c3c')
    rects2 = ax.bar(x + width/2, grover_calls, width, label='Grover Oracle Calls', color='#3498db')
    
    ax.set_ylabel('Query Count / Calls')
    ax.set_title('Query Complexity Comparison: Classical DPLL vs Grover')
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(True, linestyle=':', alpha=0.6, axis='y')
    
    # Add values on top of bars
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height}',
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom')
            
    autolabel(rects1)
    autolabel(rects2)
    
    plt.tight_layout()
    plot_path = "results/classical_vs_quantum.png"
    plt.savefig(plot_path, dpi=150)
    plt.close()
    
    # 3. Create methodology note
    methodology_text = (
        "METHODOLOGY NOTE:\n"
        "This comparison analyzes the query complexity (the number of classical database/state checks "
        "or variable assignments versus the number of quantum oracle calls) between the classical DPLL "
        "backtracking SAT-solver and Grover's quantum search algorithm.\n\n"
        "It does NOT compare wall-clock runtime. Since Grover's algorithm is executed on a classical simulator "
        "(Aer), simulating the quantum state vectors classically introduces exponential overhead, making the "
        "classical solver orders of magnitude faster in wall-clock time. The speedup analyzed here is the "
        "theoretical query complexity advantage (quadratic query reduction), which is the standard "
        "theoretical benchmark in quantum computation literature."
    )
    
    note_path = "results/methodology_note.txt"
    with open(note_path, mode='w') as file:
        file.write(methodology_text)
        
    print(methodology_text)
    print(f"\nClassical vs Quantum data saved to {csv_file_path}")
    print(f"Grouped bar chart saved to {plot_path}")
    print(f"Methodology note saved to {note_path}")

if __name__ == "__main__":
    main()
