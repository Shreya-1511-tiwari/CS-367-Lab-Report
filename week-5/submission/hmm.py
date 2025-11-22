import numpy as np
from scipy.stats import poisson

M = 10       
A_MAX = 5    

L1_req = 3
L1_ret = 3
L2_req = 4
L2_ret = 2

R_rent = 10       
C_move = 2       
C_park = 4        

GAMMA = 0.9              
Eps = 1e-4             

MAX_E = 11

def get_poisson_probs(L, max_k=MAX_E):
    probs = np.zeros(max_k + 1)
    for k in range(max_k + 1):
        probs[k] = poisson.pmf(k, L)
    probs[max_k] += 1 - np.sum(probs)
    return probs

P1r = get_poisson_probs(L1_req)
P1t = get_poisson_probs(L1_ret)
P2r = get_poisson_probs(L2_req)
P2t = get_poisson_probs(L2_ret)

def move_cost(a):
    cost = 0
    if a > 0:
        if a >= 1:
            cost += (a - 1) * C_move
    elif a < 0:
        cost += abs(a) * C_move
    return cost

def park_cost(b1, b2):
    cost = 0
    if b1 > 10:
        cost += C_park
    if b2 > 10:
        cost += C_park
    return cost

def get_stats(s, a):
    
    b1, b2 = s
    
    b1_mid = int(np.clip(b1 - a, 0, M + A_MAX))
    b2_mid = int(np.clip(b2 + a, 0, M + A_MAX))
    
    cost_base = move_cost(a) + park_cost(b1_mid, b2_mid)
    
    R_exp = -cost_base
    P_trans = {}
    
    for r1 in range(MAX_E + 1):
        for t1 in range(MAX_E + 1):
            for r2 in range(MAX_E + 1):
                for t2 in range(MAX_E + 1):
                    
                    prob = P1r[r1] * P1t[t1] * P2r[r2] * P2t[t2]
                    
                    if prob == 0:
                        continue
                        
                    rent1 = min(b1_mid, r1)
                    R1 = rent1 * R_rent
                    b1_after_req = b1_mid - rent1
                    
                    rent2 = min(b2_mid, r2)
                    R2 = rent2 * R_rent
                    b2_after_req = b2_mid - rent2
                    
                    R_total = R_exp + R1 + R2
                    
                    b1_next = int(np.clip(b1_after_req + t1, 0, M))
                    b2_next = int(np.clip(b2_after_req + t2, 0, M))

                    s_next = (b1_next, b2_next)
                    
                    if s_next not in P_trans:
                        P_trans[s_next] = (0.0, 0.0)

                    old_prob, old_R_w = P_trans[s_next]
                    
                    new_prob = old_prob + prob
                    new_R_w = old_R_w + (R_total * prob)
                    
                    P_trans[s_next] = (new_prob, new_R_w)
    
    P_final = {}
    R_final = 0.0
    
    for s_next, (prob, R_w) in P_trans.items():
        R_final += R_w
        P_final[s_next] = prob 
        
    return R_final, P_final

S = [(i, j) for i in range(M + 1) for j in range(M + 1)]
A = [a for a in range(-A_MAX, A_MAX + 1)]
N = len(S)
S_to_idx = {s: i for i, s in enumerate(S)}

policy = np.zeros(N, dtype=int) 
V = np.zeros(N)

def policy_eval(policy, V):
    while True:
        delta = 0
        V_new = np.copy(V)
        for i, s in enumerate(S):
            a = policy[i]
            
            R_exp, P_trans = get_stats(s, a)
            
            v = R_exp
            for s_next, p in P_trans.items():
                i_next = S_to_idx[s_next]
                v += GAMMA * p * V[i_next]
            
            delta = max(delta, np.abs(v - V[i]))
            V_new[i] = v
        
        V = V_new
        if delta < Eps:
            break
    return V

def policy_improve(V, policy):
    stable = True
    for i, s in enumerate(S):
        a_old = policy[i]
        
        Q_max = -float('inf')
        a_best = a_old
        
        for a in A:
            R_exp, P_trans = get_stats(s, a)
            
            q = R_exp
            for s_next, p in P_trans.items():
                i_next = S_to_idx[s_next]
                q += GAMMA * p * V[i_next]
            
            if q > Q_max:
                Q_max = q
                a_best = a
        
        if a_best != a_old:
            stable = False
        
        policy[i] = a_best
        
    return policy, stable

def policy_iter():
    current_policy = np.zeros(N, dtype=int)
    current_V = np.zeros(N)
    k = 0
    
    while True:
        k += 1
        print(f"Iter {k}: Eval...")
        current_V = policy_eval(current_policy, current_V)
        
        print(f"Iter {k}: Impr...")
        new_policy, stable = policy_improve(current_V, current_policy)
        
        if stable:
            print(f"Policy stable after {k} iterations.")
            break
        
        current_policy = new_policy
        
    return current_policy, current_V

OPT_POLICY, OPT_V = policy_iter()

print("\nOptimal Policy (Action for state (B1, B2))")
for i, s in enumerate(S):
    a = OPT_POLICY[i]
    if s[0] == M:
        print(f"State ({M}, {s[1]}): Move {a}")
    elif s[0] == 0:
        print(f"State ({0}, {s[1]}): Move {a}")
    elif s[0] == 5 and s[1] == 5:
        print(f"State (5, 5): Move {a}")