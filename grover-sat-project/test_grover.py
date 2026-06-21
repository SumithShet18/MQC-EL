# test_grover.py
import sat_instances as si
from grover_solver import solve_grover

def print_separator():
    print("=" * 80)

def string_to_assignment(s):
    """
    Converts Qiskit measured bit string (little-endian: qubit 0 is rightmost)
    into a variable assignment dictionary {var_index: boolean}.
    """
    return {i + 1: (char == '1') for i, char in enumerate(reversed(s))}

def main():
    print("STARTING GROVER SAT SOLVER TESTING AND VERIFICATION")
    print_separator()
    
    # Define instances with ground truths and number of solutions M
    instances = [
        {
            "name": "3-variable unique solution",
            "clauses": si.instance_3var_1sol,
            "num_vars": 3,
            "num_solutions": 1,
            "ground_truth": [{1: True, 2: False, 3: True}]
        },
        {
            "name": "4-variable unique solution",
            "clauses": si.instance_4var_1sol,
            "num_vars": 4,
            "num_solutions": 1,
            "ground_truth": [{1: True, 2: True, 3: True, 4: True}]
        },
        {
            "name": "5-variable unique solution",
            "clauses": si.instance_5var_1sol,
            "num_vars": 5,
            "num_solutions": 1,
            "ground_truth": [{1: True, 2: True, 3: True, 4: True, 5: True}]
        },
        {
            "name": "4-variable multiple solutions",
            "clauses": si.instance_4var_multisol,
            "num_vars": 4,
            "num_solutions": 2,
            "ground_truth": [
                {1: True, 2: True, 3: True, 4: True},
                {1: True, 2: True, 3: True, 4: False}
            ]
        }
    ]
    
    all_tests_passed = True
    
    for i, inst in enumerate(instances):
        print(f"\nTesting Instance {i+1}: {inst['name']}")
        print(f"  Number of variables: {inst['num_vars']}")
        print(f"  Ground Truth: {inst['ground_truth']}")
        
        # 1. Run Grover Solver
        counts, iterations = solve_grover(inst['clauses'], inst['num_vars'], inst['num_solutions'])
        print(f"  Computed Optimal Iterations: {iterations}")
        
        # 2. Sort and print top 5 measurement results
        sorted_counts = sorted(counts.items(), key=lambda item: item[1], reverse=True)
        print("  Top 5 Measurement Results:")
        for s, count in sorted_counts[:5]:
            assignment = string_to_assignment(s)
            is_gt = any(assignment == gt for gt in inst['ground_truth'])
            gt_flag = " [Ground Truth]" if is_gt else ""
            print(f"    Bitstring '{s}' (Assignment: {assignment}): {count} shots{gt_flag}")
            
        # 3. Calculate success probability
        success_shots = 0
        for s, count in counts.items():
            assignment = string_to_assignment(s)
            if any(assignment == gt for gt in inst['ground_truth']):
                success_shots += count
        success_prob = success_shots / 1024
        print(f"  Success Probability: {success_prob:.4f}")
        
        # 4. Assert success probability is >= 0.7
        threshold = 0.70
        if success_prob >= threshold:
            print(f"  Result: PASS (>= {threshold})")
        else:
            print(f"  Result: FAIL (< {threshold})")
            all_tests_passed = False
            
    print_separator()
    if all_tests_passed:
        print("ALL GROVER SOLVER TESTS PASSED: Success probability >= 0.7 achieved for all instances!")
    else:
        print("TEST FAILURES DETECTED! Success probability was too low for one or more instances.")
    print_separator()

if __name__ == "__main__":
    main()
