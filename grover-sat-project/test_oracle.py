# test_oracle.py
import sat_instances as si
from oracle import build_oracle
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer.primitives import SamplerV2

def print_separator():
    print("=" * 80)

def run_test_case(name, clauses, num_vars, assignment, expected_phase):
    """
    Builds the test circuit for a given SAT instance, prepares the input state,
    runs the oracle, measures the phase ancilla and clause ancillas,
    and returns whether the test passed, along with measured values.
    """
    # Create registers
    var_reg = QuantumRegister(num_vars, name='var')
    clause_reg = QuantumRegister(len(clauses), name='clause')
    phase_reg = QuantumRegister(1, name='phase')
    
    # Classical registers to hold measurements
    phase_meas = ClassicalRegister(1, name='phase_meas')
    clause_meas = ClassicalRegister(len(clauses), name='clause_meas')
    
    test_qc = QuantumCircuit(var_reg, clause_reg, phase_reg, phase_meas, clause_meas)
    
    # 1. Prepare variable register to the target assignment
    for var_num, val in assignment.items():
        if val:
            test_qc.x(var_reg[var_num - 1])
            
    # 2. Build and append the oracle circuit
    oracle_qc = build_oracle(clauses, num_vars)
    test_qc.compose(oracle_qc, inplace=True)
    
    # 3. Measure target and clause registers
    test_qc.measure(phase_reg[0], phase_meas[0])
    test_qc.measure(clause_reg, clause_meas)
    
    # 4. Run the circuit using SamplerV2 (deterministic simulation since no superposition is used)
    sampler = SamplerV2()
    job = sampler.run([test_qc], shots=1)
    result = job.result()
    
    # Get measurement results
    phase_counts = result[0].data.phase_meas.get_counts()
    clause_counts = result[0].data.clause_meas.get_counts()
    
    # Extract the measured bit string (there is only one key because execution is deterministic)
    measured_phase = list(phase_counts.keys())[0]  # Should be '0' or '1'
    measured_clauses = list(clause_counts.keys())[0]  # Should be '00...0' if uncomputed correctly
    
    # Check assertions
    phase_ok = (measured_phase == str(expected_phase))
    # Uncomputation check: all clause ancillas must return to '0'
    expected_clause_str = '0' * len(clauses)
    uncompute_ok = (measured_clauses == expected_clause_str)
    
    passed = phase_ok and uncompute_ok
    
    status = "PASS" if passed else "FAIL"
    detail = f"Assignment: {assignment} -> Phase: {measured_phase} (expected {expected_phase}), Clauses: {measured_clauses} (expected {expected_clause_str})"
    
    return passed, status, detail

def main():
    print("STARTING GROVER SAT ORACLE TESTING AND VERIFICATION")
    print_separator()
    
    instances = [
        {
            "name": "3-variable unique solution",
            "clauses": si.instance_3var_1sol,
            "num_vars": 3,
            "sat_cases": [{1: True, 2: False, 3: True}],
            "unsat_cases": [
                {1: False, 2: False, 3: False},
                {1: True, 2: True, 3: True}
            ]
        },
        {
            "name": "4-variable unique solution",
            "clauses": si.instance_4var_1sol,
            "num_vars": 4,
            "sat_cases": [{1: True, 2: True, 3: True, 4: True}],
            "unsat_cases": [
                {1: False, 2: False, 3: False, 4: False},
                {1: True, 2: True, 3: True, 4: False}
            ]
        },
        {
            "name": "5-variable unique solution",
            "clauses": si.instance_5var_1sol,
            "num_vars": 5,
            "sat_cases": [{1: True, 2: True, 3: True, 4: True, 5: True}],
            "unsat_cases": [
                {1: False, 2: False, 3: False, 4: False, 5: False},
                {1: True, 2: True, 3: True, 4: True, 5: False}
            ]
        },
        {
            "name": "4-variable multiple solutions",
            "clauses": si.instance_4var_multisol,
            "num_vars": 4,
            "sat_cases": [
                {1: True, 2: True, 3: True, 4: True},
                {1: True, 2: True, 3: True, 4: False}
            ],
            "unsat_cases": [
                {1: False, 2: False, 3: False, 4: False},
                {1: False, 2: True, 3: True, 4: True}
            ]
        }
    ]
    
    all_tests_passed = True
    
    for i, inst in enumerate(instances):
        print(f"\nInstance {i+1}: {inst['name']}")
        
        # 1. Print scaling metrics for report
        oracle_circuit = build_oracle(inst['clauses'], inst['num_vars'])
        print(f"  Oracle Qubits: {oracle_circuit.num_qubits} (Vars: {inst['num_vars']}, Clauses: {len(inst['clauses'])}, Phase: 1)")
        print(f"  Oracle Depth: {oracle_circuit.depth()}")
        print(f"  Oracle Total Gates: {oracle_circuit.size()}")
        print(f"  Oracle Gate Operations: {dict(oracle_circuit.count_ops())}")
        
        # 2. Run SAT (satisfying) test cases
        print("  Running Test Cases:")
        for case in inst['sat_cases']:
            passed, status, detail = run_test_case(inst['name'], inst['clauses'], inst['num_vars'], case, expected_phase=1)
            print(f"    [{status}] {detail}")
            if not passed:
                all_tests_passed = False
                
        # 3. Run UNSAT (non-satisfying) test cases
        for case in inst['unsat_cases']:
            passed, status, detail = run_test_case(inst['name'], inst['clauses'], inst['num_vars'], case, expected_phase=0)
            print(f"    [{status}] {detail}")
            if not passed:
                all_tests_passed = False
                
    print_separator()
    if all_tests_passed:
        print("ALL ORACLE TESTS PASSED: Phase oracle functions correctly on all satisfying/non-satisfying states!")
    else:
        print("ORACLE TEST FAILURES DETECTED! Please check construction logic.")
    print_separator()

if __name__ == "__main__":
    main()
