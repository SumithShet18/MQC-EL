import qiskit
import qiskit_aer
from qiskit import QuantumCircuit
from qiskit_aer.primitives import SamplerV2
from qiskit.visualization import plot_histogram

# 1. Print version numbers for reproducibility
print("Qiskit version:", qiskit.__version__)
print("Qiskit Aer version:", qiskit_aer.__version__)

# 2. Build a simple 2-qubit Bell state circuit:
# - Hadamard gate on qubit 0 to put it in superposition
# - CNOT gate from qubit 0 to qubit 1 to entangle them
qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)

# 3. Add measurements to all qubits (registers default to 'meas' name)
qc.measure_all()

# 4. Initialize the Aer Sampler primitive
# Running on the local simulator
sampler = SamplerV2()

# 5. Run the circuit using the modern primitives approach
# The run method accepts an iterable of PUBs (Primitive Unified Blocs)
job = sampler.run([qc], shots=1024)
result = job.result()

# 6. Retrieve the results for the first circuit execution
pub_result = result[0]
counts = pub_result.data.meas.get_counts()

# 7. Print the measurement counts dictionary
print("Measurement counts:", counts)

# 8. Save a bar chart of the counts as bell_state_check.png
fig = plot_histogram(counts)
fig.savefig("bell_state_check.png")
print("Bar chart saved as 'bell_state_check.png'.")
