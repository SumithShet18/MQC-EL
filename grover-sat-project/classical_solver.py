# classical_solver.py
import time
import itertools

def solve_brute_force(clauses, num_vars):
    """
    Brute-force SAT solver.
    Tries all 2^num_vars assignments, checks which ones satisfy all clauses,
    and returns all satisfying assignments and the total wall-clock runtime.
    """
    start_time = time.perf_counter()
    satisfying_assignments = []
    
    # Generate all 2^num_vars combinations of True/False
    for assignment_tuple in itertools.product([True, False], repeat=num_vars):
        # Map variables 1..num_vars to their truth values
        assignment = {i + 1: val for i, val in enumerate(assignment_tuple)}
        
        # Verify if assignment satisfies every clause in the CNF
        satisfied = True
        for clause in clauses:
            clause_satisfied = False
            for lit in clause:
                var = abs(lit)
                val = assignment[var]
                if lit > 0:
                    if val:
                        clause_satisfied = True
                        break
                else:
                    if not val:
                        clause_satisfied = True
                        break
            if not clause_satisfied:
                satisfied = False
                break
        
        if satisfied:
            satisfying_assignments.append(assignment)
            
    runtime = time.perf_counter() - start_time
    return satisfying_assignments, runtime

def solve_dpll(clauses, num_vars):
    """
    DPLL SAT solver with unit propagation and backtracking.
    Returns the first satisfying assignment found, the count of variable assignments tried,
    and the wall-clock runtime.
    """
    start_time = time.perf_counter()
    assignment_tries = 0
    
    def dpll(current_clauses, assignment):
        nonlocal assignment_tries
        
        # Unit Propagation Loop
        assignment = assignment.copy()
        while True:
            simplified_clauses = []
            unit_literal = None
            
            for clause in current_clauses:
                simplified_clause = []
                is_satisfied = False
                for lit in clause:
                    var = abs(lit)
                    if var in assignment:
                        val = assignment[var]
                        # If literal evaluates to True, the clause is satisfied
                        if (lit > 0 and val) or (lit < 0 and not val):
                            is_satisfied = True
                            break
                    else:
                        simplified_clause.append(lit)
                
                if is_satisfied:
                    continue  # Skip satisfied clause
                
                # If clause is empty and not satisfied, we have a conflict
                if len(simplified_clause) == 0:
                    return None
                
                simplified_clauses.append(simplified_clause)
                # Keep track of the first unit clause (length 1)
                if len(simplified_clause) == 1 and unit_literal is None:
                    unit_literal = simplified_clause[0]
            
            # If we found a unit clause, propagate it
            if unit_literal is not None:
                var = abs(unit_literal)
                val = unit_literal > 0
                assignment[var] = val
                assignment_tries += 1
                current_clauses = simplified_clauses
                continue
            else:
                break
        
        # If all clauses are satisfied, we've found a solution
        if len(simplified_clauses) == 0:
            # Default any remaining unassigned variables to True
            for v in range(1, num_vars + 1):
                if v not in assignment:
                    assignment[v] = True
                    assignment_tries += 1
            return assignment
        
        # Choose the first unassigned variable to branch on
        branch_var = None
        for v in range(1, num_vars + 1):
            if v not in assignment:
                branch_var = v
                break
        
        if branch_var is None:
            return None
        
        # Branch 1: Set branch_var to True
        assignment_tries += 1
        assignment_t = assignment.copy()
        assignment_t[branch_var] = True
        res = dpll(simplified_clauses, assignment_t)
        if res is not None:
            return res
            
        # Branch 2: Set branch_var to False
        assignment_tries += 1
        assignment_f = assignment.copy()
        assignment_f[branch_var] = False
        res = dpll(simplified_clauses, assignment_f)
        return res

    final_assignment = dpll(clauses, {})
    runtime = time.perf_counter() - start_time
    return final_assignment, assignment_tries, runtime
