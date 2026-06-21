# sat_instances.py

# =====================================================================
# Instance 1: 3 variables, exactly 1 satisfying assignment
# Ground truth: {1: True, 2: False, 3: True}
# =====================================================================
instance_3var_1sol = [
    [1, 2, 3],      # Rules out FFF
    [1, 2, -3],     # Rules out FFT
    [1, -2, 3],     # Rules out FTF
    [1, -2, -3],    # Rules out FTT
    [-1, 2, 3],     # Rules out TFF
    [-1, -2, 3],    # Rules out TTF
    [-1, -2, -3]    # Rules out TTT
]

# =====================================================================
# Instance 2: 4 variables, exactly 1 satisfying assignment
# Ground truth: {1: True, 2: True, 3: True, 4: True}
# =====================================================================
instance_4var_1sol = [
    [1, 2, 3],
    [1, 2, -3],
    [1, -2, 3],
    [1, -2, -3],
    [-1, 2, 3],
    [-1, 2, -3],
    [-1, -2, 3],
    [-1, -2, 4]
]

# =====================================================================
# Instance 3: 5 variables, exactly 1 satisfying assignment
# Ground truth: {1: True, 2: True, 3: True, 4: True, 5: True}
# =====================================================================
instance_5var_1sol = [
    [1, 2, 3],
    [1, 2, -3],
    [1, -2, 3],
    [1, -2, -3],
    [-1, 2, 3],
    [-1, 2, -3],
    [-1, -2, 3],
    [-1, -2, 4],
    [-1, -2, 5]
]

# =====================================================================
# Instance 4: 4 variables, multiple (exactly 2) satisfying assignments
# Ground truth: 
# - {1: True, 2: True, 3: True, 4: True}
# - {1: True, 2: True, 3: True, 4: False}
# =====================================================================
instance_4var_multisol = [
    [1, 2, 3],
    [1, 2, -3],
    [1, -2, 3],
    [1, -2, -3],
    [-1, 2, 3],
    [-1, 2, -3],
    [-1, -2, 3]
]
