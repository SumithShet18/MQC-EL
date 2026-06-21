# diffuser.py
from qiskit import QuantumCircuit, QuantumRegister

def build_diffuser(num_vars):
    """
    Builds the standard Grover diffuser circuit (inversion-about-the-mean operator)
    acting on the variable qubits.
    
    Parameters:
        num_vars (int): Number of variable qubits.
        
    Returns:
        QuantumCircuit: Diffuser circuit acting on 'num_vars' qubits.
    """
    qr = QuantumRegister(num_vars, name='var')
    qc = QuantumCircuit(qr)
    
    # 1. Apply H to all variable qubits
    qc.h(qr)
    
    # 2. Apply X to all variable qubits
    qc.x(qr)
    
    # 3. Apply multi-controlled Z on the variable register
    # We do H on the last qubit, MCX controlled by all other variable qubits targeting the last, and H on the last.
    if num_vars > 1:
        qc.h(qr[-1])
        qc.mcx(list(qr[:-1]), qr[-1])
        qc.h(qr[-1])
    else:
        # If there's only 1 variable, it's a simple Z gate
        qc.z(qr[0])
        
    # 4. Apply X to all variable qubits
    qc.x(qr)
    
    # 5. Apply H to all variable qubits
    qc.h(qr)
    
    return qc
