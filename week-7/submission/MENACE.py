import numpy as np
import random
from collections import defaultdict

GAMMA = 1.0
EPSILON = 0.1
EP_COUNT = 500000

STICK = 0
HIT = 1

def get_deck():
    Deck = [1] * 4 + list(range(2, 10)) * 4 + [10] * 16
    return Deck

def get_card(Deck):
    return random.choice(Deck)

def get_sum(Hand):
    Sum = sum(Hand)
    usable_ace = 1 in Hand and Sum + 10 <= 21
    if usable_ace:
        Sum += 10
    return Sum, usable_ace

def get_state(P_hand, D_hand):
    P_sum, usable_ace = get_sum(P_hand)
    D_card = D_hand[0]
    
    if P_sum < 12 or P_sum > 21:
        return None
        
    return (P_sum, D_card, usable_ace)

def init_Q_Pi():
    Q = defaultdict(float) 
    
    Pi = {}
    
    for P_sum in range(12, 22):
        for D_card in range(1, 11):
            for use_ace in [True, False]:
                s = (P_sum, D_card, use_ace)
                
                Q[(s, HIT)] = 0.0
                Q[(s, STICK)] = 0.0
                
                Pi[s] = (STICK, 0.0, 0.0)

    return Q, Pi

def get_best_action(Q, s):
    Q_hit = Q[(s, HIT)]
    Q_stick = Q[(s, STICK)]
    
    if Q_hit > Q_stick:
        return HIT, Q_hit, Q_stick
    else:
        return STICK, Q_hit, Q_stick

def choose_a_eps(s, Pi):
    best_a, _, _ = Pi[s]
    
    if random.random() < EPSILON:
        return random.choice([HIT, STICK])
    else:
        return best_a

def mc_control():
    Q, Pi = init_Q_Pi()
    Returns = defaultdict(list) 

    for ep in range(EP_COUNT):
        
        def policy_temp(s):
            return choose_a_eps(s, Pi)
            
        P_hand = []
        D_hand = []
        episode = [] 
        
        Deck = get_deck()
        P_hand.append(get_card(Deck))
        D_hand.append(get_card(Deck))
        P_hand.append(get_card(Deck))
        D_hand.append(get_card(Deck))
        
        done = False
        R_final = 0
        
        a = HIT
        while True:
            s = get_state(P_hand, D_hand)
            
            if s is not None:
                a = policy_temp(s)
            
            episode.append((s, a, 0))
            
            if s is not None and a == STICK:
                break
            
            P_hand.append(get_card(Deck))
            P_sum, _ = get_sum(P_hand)
            
            if P_sum > 21:
                done = True
                R_final = -1
                break
        
        if not done:
            D_sum, _ = get_sum(D_hand)
            while D_sum < 17:
                D_hand.append(get_card(Deck))
                D_sum, _ = get_sum(D_hand)
                
            P_sum, _ = get_sum(P_hand)
            
            if D_sum > 21:
                R_final = 1
            elif P_sum > D_sum:
                R_final = 1
            elif P_sum < D_sum:
                R_final = -1
            else:
                R_final = 0
        
        G = 0 
        
        if episode[-1][0] is not None:
            s_last, a_last, _ = episode[-1]
            episode[-1] = (s_last, a_last, R_final)
        else:
            for i in reversed(range(len(episode))):
                s_i, a_i, _ = episode[i]
                if s_i is not None:
                    episode[i] = (s_i, a_i, R_final)
                    break
        
        visited_sa = set()
        
        for t in reversed(range(len(episode))):
            s_t, a_t, R_t = episode[t]
            G = GAMMA * G + R_t
            
            if s_t is not None:
                sa = (s_t, a_t)
                
                if sa not in visited_sa:
                    Returns[sa].append(G)
                    Q[sa] = np.mean(Returns[sa])
                    visited_sa.add(sa)
                    
                    best_a, Q_hit, Q_stick = get_best_action(Q, s_t)
                    Pi[s_t] = (best_a, Q_hit, Q_stick)
        
        if (ep + 1) % 50000 == 0:
            print(f"Ep {ep + 1}")
            
    return Pi

OPT_PI = mc_control()

print("Optimal Policy (A: Ace is Usable, N: Ace is Not Usable)")
print("S: Stick (0), H: Hit (1)")
print("---------------------------------------------------------")

print("Usable Ace:")
print("  D| 1  2  3  4  5  6  7  8  9  10")
print("--+-------------------------------")
for P_sum in range(20, 11, -1):
    row = f" {P_sum}|"
    for D_card in range(1, 11):
        s = (P_sum, D_card, True)
        a = OPT_PI.get(s, (STICK,))[0]
        row += f" { 'S' if a == STICK else 'H'}"
    print(row)

print("\nNon-Usable Ace:")
print("  D| 1  2  3  4  5  6  7  8  9  10")
print("--+-------------------------------")
for P_sum in range(20, 11, -1):
    row = f" {P_sum}|"
    for D_card in range(1, 11):
        s = (P_sum, D_card, False)
        a = OPT_PI.get(s, (STICK,))[0]
        row += f" { 'S' if a == STICK else 'H'}"
    print(row)