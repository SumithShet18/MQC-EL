# experiment_scaling.py
import os
import csv
import numpy as np
import matplotlib.pyplot as plt
import sat_instances as si
from oracle import build_oracle
from diffuser import build_diffuser
from grover_solver import solve_grover
from qiskit import QuantumCircuit, QuantumRegister

def string_to_assignment(s):
    return {i + 1: (char == '1') for i, char in enumerate(reversed(s))}

def calculate_success_probability(counts, ground_truth):
    success_shots = 0
    for s, count in counts.items():
        assignment = string_to_assignment(s)
        if any(assignment == gt for gt in ground_truth):
            success_shots += count
    return success_shots / 1024

def build_full_grover_circuit(clauses, num_vars, iterations):
    var_reg = QuantumRegister(num_vars, name='var')
    clause_reg = QuantumRegister(len(clauses), name='clause')
    phase_reg = QuantumRegister(1, name='phase')
    
    qc = QuantumCircuit(var_reg, clause_reg, phase_reg)
    qc.h(var_reg)
    qc.x(phase_reg[0])
    qc.h(phase_reg[0])
    
    oracle_circuit = build_oracle(clauses, num_vars)
    diffuser_circuit = build_diffuser(num_vars)
    
    for _ in range(iterations):
        qc.compose(oracle_circuit, inplace=True)
        qc.compose(diffuser_circuit, qubits=list(var_reg), inplace=True)
        
    qc.h(phase_reg[0])
    qc.x(phase_reg[0])
    return qc

def main():
    os.makedirs("results", exist_ok=True)
    
    instances = [
        {
            "name": "3var_1sol",
            "clauses": si.instance_3var_1sol,
            "num_vars": 3,
            "num_solutions": 1,
            "ground_truth": [{1: True, 2: False, 3: True}]
        },
        {
            "name": "4var_1sol",
            "clauses": si.instance_4var_1sol,
            "num_vars": 4,
            "num_solutions": 1,
            "ground_truth": [{1: True, 2: True, 3: True, 4: True}]
        },
        {
            "name": "5var_1sol",
            "clauses": si.instance_5var_1sol,
            "num_vars": 5,
            "num_solutions": 1,
            "ground_truth": [{1: True, 2: True, 3: True, 4: True, 5: True}]
        },
        {
            "name": "4var_multisol",
            "clauses": si.instance_4var_multisol,
            "num_vars": 4,
            "num_solutions": 2,
            "ground_truth": [
                {1: True, 2: True, 3: True, 4: True},
                {1: True, 2: True, 3: True, 4: False}
            ]
        }
    ]
    
    csv_file_path = "results/scaling_data.csv"
    
    scaling_records = []
    
    print("Collecting Grover scaling data:")
    for inst in instances:
        name = inst["name"]
        num_vars = inst["num_vars"]
        num_solutions = inst["num_solutions"]
        ground_truth = inst["ground_truth"]
        
        # Determine optimal iterations
        opt_iterations = int(np.floor((np.pi / 4) * np.sqrt((2 ** num_vars) / num_solutions)))
        opt_iterations = max(1, opt_iterations)
        
        # Build circuits to measure size and depth
        oracle_qc = build_oracle(inst["clauses"], num_vars)
        oracle_depth = oracle_qc.depth()
        oracle_gate_count = oracle_qc.size()
        
        full_grover_qc = build_full_grover_circuit(inst["clauses"], num_vars, opt_iterations)
        full_depth = full_grover_qc.depth()
        full_gate_count = full_grover_qc.size()
        
        # Get success probability
        counts, _ = solve_grover(inst["clauses"], num_vars, num_solutions)
        success_prob = calculate_success_probability(counts, ground_truth)
        
        record = {
            "instance_name": name,
            "num_vars": num_vars,
            "oracle_depth": oracle_depth,
            "oracle_gate_count": oracle_gate_count,
            "full_depth": full_depth,
            "full_gate_count": full_gate_count,
            "success_probability": success_prob
        }
        scaling_records.append(record)
        print(f"  {name} ({num_vars} vars) -> Oracle Gates: {oracle_gate_count}, Grover Depth: {full_depth}, Success Prob: {success_prob:.4f}")
        
    # Write to CSV
    with open(csv_file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([
            "instance_name", "num_vars", "oracle_depth", "oracle_gate_count",
            "full_depth", "full_gate_count", "success_probability"
        ])
        for rec in scaling_records:
            writer.writerow([
                rec["instance_name"], rec["num_vars"], rec["oracle_depth"], rec["oracle_gate_count"],
                rec["full_depth"], rec["full_gate_count"], rec["success_probability"]
            ])
            
    # Filter unique solution instances (3var_1sol, 4var_1sol, 5var_1sol) for clean scaling plots
    single_sol_records = [r for r in scaling_records if "1sol" in r["instance_name"]]
    single_sol_vars = [r["num_vars"] for r in single_sol_records]
    single_sol_gates = [r["oracle_gate_count"] for r in single_sol_records]
    single_sol_depths = [r["full_depth"] for r in single_sol_records]
    
    # Plot (a): Oracle gate count vs number of variables
    plt.figure(figsize=(7, 5))
    plt.plot(single_sol_vars, single_sol_gates, marker='s', color='orange', linewidth=2, label='Oracle Gate Count')
    plt.title("Oracle Gate Count Scaling (Unique Solution)")
    plt.xlabel("Number of Variables (n)")
    plt.ylabel("Gate Count")
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.xticks(single_sol_vars)
    plt.legend()
    plt.savefig("results/scaling_gate_count.png", dpi=150)
    plt.close()
    
    # Plot (b): Full Grover circuit depth vs number of variables
    plt.figure(figsize=(7, 5))
    plt.plot(single_sol_vars, single_sol_depths, marker='d', color='green', linewidth=2, label='Full Grover Depth')
    plt.title("Full Grover Circuit Depth Scaling (Unique Solution)")
    plt.xlabel("Number of Variables (n)")
    plt.ylabel("Circuit Depth")
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.xticks(single_sol_vars)
    plt.legend()
    plt.savefig("results/scaling_circuit_depth.png", dpi=150)
    plt.close()
    
    print(f"\nScaling data successfully written to {csv_file_path}")
    print("Scaling plots saved as 'results/scaling_gate_count.png' and 'results/scaling_circuit_depth.png'")

if __name__ == "__main__":
    main()
