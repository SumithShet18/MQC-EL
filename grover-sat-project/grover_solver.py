# grover_solver.py
import numpy as np
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer.primitives import SamplerV2
from oracle import build_oracle
from diffuser import build_diffuser

def solve_grover(clauses, num_vars, num_solutions, custom_iterations=None):
    """
    Assembles and runs the full Grover's search circuit for a SAT instance.
    
    Parameters:
        clauses (list of list of int): CNF clauses.
        num_vars (int): Number of variable qubits.
        num_solutions (int): Number of known satisfying solutions (M).
        custom_iterations (int, optional): Override for Grover iterations count.
        
    Returns:
        dict: Raw measurement counts from Aer SamplerV2.
        int: Iteration count used.
    """
    # 1. Compute optimal iteration count or use custom override
    if custom_iterations is not None:
        optimal_iterations = custom_iterations
    else:
        optimal_iterations = int(np.floor((np.pi / 4) * np.sqrt((2 ** num_vars) / num_solutions)))
        # Ensure at least 1 iteration if calculation results in 0 (e.g. for M near 2^n)
        optimal_iterations = max(1, optimal_iterations)
    
    # 2. Set up quantum and classical registers
    var_reg = QuantumRegister(num_vars, name='var')
    clause_reg = QuantumRegister(len(clauses), name='clause')
    phase_reg = QuantumRegister(1, name='phase')
    meas_reg = ClassicalRegister(num_vars, name='meas')
    
    qc = QuantumCircuit(var_reg, clause_reg, phase_reg, meas_reg)
    
    # 3. Initialize uniform superposition on variables
    qc.h(var_reg)
    
    # 4. Prepare phase ancilla in the |-> state (X then H)
    qc.x(phase_reg[0])
    qc.h(phase_reg[0])
    
    # 5. Build and append the oracle and diffuser circuits for computed iterations
    oracle_circuit = build_oracle(clauses, num_vars)
    diffuser_circuit = build_diffuser(num_vars)
    
    for _ in range(optimal_iterations):
        # Apply oracle (acts on all qubits)
        qc.compose(oracle_circuit, inplace=True)
        # Apply diffuser (acts only on variable qubits)
        qc.compose(diffuser_circuit, qubits=list(var_reg), inplace=True)
        
    # 6. Return phase ancilla back to |0> (H then X)
    qc.h(phase_reg[0])
    qc.x(phase_reg[0])
    
    # 7. Measure variable register
    qc.measure(var_reg, meas_reg)
    
    # 8. Simulate using Aer SamplerV2
    sampler = SamplerV2()
    job = sampler.run([qc], shots=1024)
    result = job.result()
    
    # Extract counts from measurement register
    counts = result[0].data.meas.get_counts()
    
    return counts, optimal_iterations
