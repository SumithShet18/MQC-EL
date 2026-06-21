# oracle.py
from qiskit import QuantumCircuit, QuantumRegister

def build_oracle(clauses, num_vars):
    """
    Builds a Qiskit QuantumCircuit representing the phase oracle for a 3-SAT problem.
    
    Parameters:
        clauses (list of list of int): CNF clauses (positive = variable, negative = negated variable).
        num_vars (int): Number of variable qubits.
        
    Returns:
        QuantumCircuit: The complete oracle circuit with registers:
                        'var' (variable qubits),
                        'clause' (clause ancillas),
                        'phase' (phase ancilla).
    """
    # 1. Define separate registers for clarity
    var_reg = QuantumRegister(num_vars, name='var')
    clause_reg = QuantumRegister(len(clauses), name='clause')
    phase_reg = QuantumRegister(1, name='phase')
    
    qc = QuantumCircuit(var_reg, clause_reg, phase_reg)
    
    # Helper function to evaluate or uncompute clause logic
    def apply_clause_logic(clause, clause_idx, is_uncompute=False):
        control_qubits = []
        x_qubits = []
        
        # 1-based indexing in clauses maps to 0-based indexing in var_reg
        for lit in clause:
            var_idx = abs(lit) - 1
            control_qubits.append(var_reg[var_idx])
            # If variable is a positive literal in CNF, unsatisfying is False (0), so apply X gate
            if lit > 0:
                x_qubits.append(var_reg[var_idx])
        
        if not is_uncompute:
            # Initialize clause ancilla to |1> (assume satisfied unless proven otherwise)
            qc.x(clause_reg[clause_idx])
            
            # Apply X gates on control-on-0 inputs (positive literals)
            if x_qubits:
                qc.x(x_qubits)
            
            # If all literals are in their unsatisfying states, flip clause ancilla to |0>
            qc.mcx(control_qubits, clause_reg[clause_idx])
            
            # Restore variables (uncompute control-on-0 mapping)
            if x_qubits:
                qc.x(x_qubits)
        else:
            # Uncomputation logic is the exact reverse of the computation logic
            if x_qubits:
                qc.x(x_qubits)
            qc.mcx(control_qubits, clause_reg[clause_idx])
            if x_qubits:
                qc.x(x_qubits)
            qc.x(clause_reg[clause_idx])

    # Step 1: Compute satisfaction of each clause into its clause ancilla
    for i, clause in enumerate(clauses):
        apply_clause_logic(clause, i, is_uncompute=False)
        
    # Step 2: Target the phase ancilla only when all clauses are satisfied (all clause ancillas are 1)
    qc.mcx(list(clause_reg), phase_reg[0])
    
    # Step 3: Uncompute clause satisfaction to avoid leaving garbage entanglement
    for i in reversed(range(len(clauses))):
        apply_clause_logic(clauses[i], i, is_uncompute=True)
        
    return qc
