# test_classical.py
import sat_instances as si
from classical_solver import solve_brute_force, solve_dpll

def print_separator():
    print("=" * 70)

def main():
    # Define instances list with metadata
    instances = [
        {
            "name": "3-variable unique solution",
            "clauses": si.instance_3var_1sol,
            "num_vars": 3,
            "ground_truth": [{1: True, 2: False, 3: True}]
        },
        {
            "name": "4-variable unique solution",
            "clauses": si.instance_4var_1sol,
            "num_vars": 4,
            "ground_truth": [{1: True, 2: True, 3: True, 4: True}]
        },
        {
            "name": "5-variable unique solution",
            "clauses": si.instance_5var_1sol,
            "num_vars": 5,
            "ground_truth": [{1: True, 2: True, 3: True, 4: True, 5: True}]
        },
        {
            "name": "4-variable multiple solutions",
            "clauses": si.instance_4var_multisol,
            "num_vars": 4,
            "ground_truth": [
                {1: True, 2: True, 3: True, 4: True},
                {1: True, 2: True, 3: True, 4: False}
            ]
        }
    ]

    print("STARTING CLASSICAL SAT SOLVER TESTING AND VERIFICATION")
    print_separator()

    all_passed = True

    for i, inst in enumerate(instances):
        print(f"Testing Instance {i+1}: {inst['name']}")
        print(f"Number of variables: {inst['num_vars']}")
        print(f"Clauses: {inst['clauses']}")
        print(f"Ground Truth solutions: {inst['ground_truth']}")
        
        # 1. Run Brute-Force Solver
        bf_sols, bf_time = solve_brute_force(inst['clauses'], inst['num_vars'])
        print(f"\n[Brute-Force Solver]")
        print(f"  Satisfying assignments found: {bf_sols}")
        print(f"  Runtime: {bf_time * 1000:.4f} ms")
        
        # Verify Brute-Force solutions set matches ground truth set
        # We compare sets of frozensets of items to ignore ordering
        bf_sols_set = {frozenset(sol.items()) for sol in bf_sols}
        gt_sols_set = {frozenset(sol.items()) for sol in inst['ground_truth']}
        bf_match = (bf_sols_set == gt_sols_set)
        print(f"  Ground truth match: {'PASS' if bf_match else 'FAIL'}")
        
        # 2. Run DPLL Solver
        dpll_sol, dpll_tries, dpll_time = solve_dpll(inst['clauses'], inst['num_vars'])
        print(f"\n[DPLL Solver]")
        print(f"  First satisfying assignment found: {dpll_sol}")
        print(f"  Assignment-try count: {dpll_tries}")
        print(f"  Runtime: {dpll_time * 1000:.4f} ms")
        
        # Verify DPLL solution is part of the ground truth
        dpll_match = False
        if dpll_sol is not None:
            dpll_sol_set = frozenset(dpll_sol.items())
            dpll_match = (dpll_sol_set in gt_sols_set)
        print(f"  Ground truth match: {'PASS' if dpll_match else 'FAIL'}")
        
        if not bf_match or not dpll_match:
            all_passed = False
            
        print_separator()

    if all_passed:
        print("ALL TESTS PASSED: Solvers match the hand-verified ground truth!")
    else:
        print("TEST FAILURES OCCURRED! Please debug the instance definitions or solver algorithms.")

if __name__ == "__main__":
    main()
