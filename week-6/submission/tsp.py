import numpy as np
import random

# --- Params ---

W_COUNT = 300
Alpha = 0.5
Gamma = 0.99
Lambda = 0.9

# State bounds
X_MIN = -1.2
X_MAX = 0.6
V_MIN = -0.07
V_MAX = 0.07

# Discretization
N_X = 10
N_V = 10

# Actions: -1 (Reverse), 0 (Neutral), 1 (Forward)
A_VALS = [-1, 0, 1]
A_COUNT = len(A_VALS)

# --- Features ---

def get_feat_idx(x, v, a_idx):
    
    x_bin = int(((x - X_MIN) / (X_MAX - X_MIN)) * N_X)
    v_bin = int(((v - V_MIN) / (V_MAX - V_MIN)) * N_V)

    x_bin = np.clip(x_bin, 0, N_X - 1)
    v_bin = np.clip(v_bin, 0, N_V - 1)
    
    idx = a_idx * (N_X * N_V) + x_bin * N_V + v_bin
    return idx

def get_Q(w, s, a_idx):
    x, v = s
    idx = get_feat_idx(x, v, a_idx)
    return w[idx]

# --- Environment ---

def move(s, a):
    x, v = s
    
    v_new = v + 0.001 * A_VALS[a] - 0.0025 * np.cos(3 * x)
    v_new = np.clip(v_new, V_MIN, V_MAX)
    
    x_new = x + v_new
    
    if x_new < X_MIN:
        x_new = X_MIN
        v_new = 0.0
    
    s_n = (x_new, v_new)
    
    R = -1.0
    done = False
    
    if x_new >= X_MAX:
        R = 0.0
        done = True
        
    return s_n, R, done

def start_ep():
    x = random.uniform(-0.6, -0.4)
    v = 0.0
    return (x, v)

# --- SARSA(lambda) ---

def choose_a(w, s, eps):
    if random.random() < eps:
        return random.choice(range(A_COUNT))
    else:
        Q_vals = [get_Q(w, s, a_idx) for a_idx in range(A_COUNT)]
        return np.argmax(Q_vals)

def sarsa_l(ep_count, w_init=None):
    
    w = w_init if w_init is not None else np.zeros(W_COUNT)
    
    for ep in range(ep_count):
        
        e = np.zeros(W_COUNT)
        s = start_ep()
        a = choose_a(w, s, 0.1)
        
        while True:
            s_n, R, done = move(s, a)
            
            if done:
                Q = get_Q(w, s, a)
                Q_n = 0.0
            else:
                a_n = choose_a(w, s_n, 0.1)
                Q = get_Q(w, s, a)
                Q_n = get_Q(w, s_n, a_n)
            
            delta = R + Gamma * Q_n - Q
            
            f_idx = get_feat_idx(s[0], s[1], a)
            
            e[f_idx] += 1
            
            w += Alpha * delta * e
            
            e *= Gamma * Lambda
            
            s = s_n
            a = a_n
            
            if done:
                break
                
        if (ep + 1) % 1000 == 0:
            print(f"Ep {ep + 1}")
            
    return w

# --- Run ---

EPISODES = 10000

print("Start Sarsa(lambda)")
W_FINAL = sarsa_l(EPISODES)
print("Done")

def test_a(w, s):
    Q_vals = [get_Q(w, s, a_idx) for a_idx in range(A_COUNT)]
    return np.argmax(Q_vals)

def test_p(w, max_steps=1000):
    s = start_ep()
    steps = 0
    while steps < max_steps:
        a = test_a(w, s)
        s, R, done = move(s, a)
        steps += 1
        if done:
            return steps
    return max_steps

runs = 100
total_s = 0
for _ in range(runs):
    total_s += test_p(W_FINAL)
    
print(f"\nAvg Steps: {total_s / runs}")