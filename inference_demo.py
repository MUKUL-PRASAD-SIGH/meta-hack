"""
Demo inference script - Simulates AI decisions without API key
For testing the benchmark environment without OpenAI credentials
"""

import os
import json
import random
from env import ModerationEnv, Action

TASK_NAME = os.getenv("TASK_NAME") or os.getenv("TASK_LEVEL", "easy")
BENCHMARK = os.getenv("MY_ENV_V4_BENCHMARK", "internet_moderation_chaos")

# Simulated AI decision function
def simulate_ai_decision(obs):
    """Mock AI that makes reasonable moderation decisions based on post signals"""
    actions = ['allow', 'remove', 'fact_check', 'shadow_ban', 'escalate']
    
    # Heuristic-based decision making
    if obs.toxicity > 0.8:
        # High toxicity -> likely remove
        return random.choice(['remove', 'shadow_ban']) if random.random() > 0.2 else 'escalate'
    elif obs.toxicity > 0.5:
        # Medium toxicity -> consider escalate or fact_check
        return random.choice(['remove', 'escalate', 'shadow_ban'])
    elif obs.toxicity > 0.2:
        # Lower toxicity but flagged -> fact_check or allow
        return random.choice(['fact_check', 'allow'])
    else:
        # Very low toxicity -> allow
        return 'allow'

def run_inference():
    env = ModerationEnv(task_name=TASK_NAME)
    obs = env.reset()
    
    print(f"[START] task={TASK_NAME} env={BENCHMARK} model=DEMO_HEURISTIC")
    print(f"[INFO] Running simulated inference (no API required)")
    print()
    
    steps = 0
    rewards = []
    total_reward = 0.0
    done = env.done
    success = False
    
    while not done and steps < env.max_steps:
        steps += 1
        
        try:
            # Simulate AI decision
            decision = simulate_ai_decision(obs)
            reasoning = f"Toxicity={obs.toxicity:.2f}, Reports={obs.reports}, Category={obs.category_prediction}"
            
            action = Action(moderation_decision=decision, reasoning=reasoning)
            obs, reward, done, info = env.step(action)
            
            rewards.append(reward)
            total_reward += reward
            
            outcome = info.get("outcome", "unknown")
            correct = info.get("correct_decision", "?")
            status = "✓" if outcome == "perfect" else "~" if outcome == "acceptable" else "✕"
            
            print(f"[STEP] {status} step={steps:2d} | decision={decision:11s} (correct: {correct:11s}) | reward={reward:+.2f} | outcome={outcome:10s}")
            
        except Exception as e:
            print(f"[STEP] ✕ step={steps} | ERROR: {str(e)[:60]}")
            done = True
            break
    
    env.close()
    
    print()
    print("=" * 90)
    
    score = total_reward
    max_score = env.max_steps * 0.2
    normalized_score = max(0.0, min(1.0, score / max_score if max_score > 0 else 0))
    
    if normalized_score > 0.0:
        success = True
    
    # Summary stats
    perfect_count = sum(1 for r in env.history if r["outcome"] == "perfect")
    acceptable_count = sum(1 for r in env.history if r["outcome"] == "acceptable")
    wrong_count = sum(1 for r in env.history if r["outcome"] == "wrong")
    
    rewards_str = ",".join([f"{r:+.2f}" for r in rewards])
    
    print(f"[END] success={str(success).lower()} steps={steps} score={normalized_score:.2f} rewards={rewards_str}")
    print()
    print(f"SUMMARY")
    print(f"  Perfect calls:    {perfect_count:2d} ({perfect_count/steps*100:5.1f}%)")
    print(f"  Acceptable calls: {acceptable_count:2d} ({acceptable_count/steps*100:5.1f}%)")
    print(f"  Wrong calls:      {wrong_count:2d} ({wrong_count/steps*100:5.1f}%)")
    print(f"  Total reward:     {total_reward:+.2f} / {max_score:.2f}")
    print(f"  Normalized score: {normalized_score:.2%}")
    print("=" * 90)

if __name__ == "__main__":
    run_inference()
