import os
from typing import Dict, Any
from pydantic import BaseModel, Field

class Observation(BaseModel):
    post_id: int
    content: str
    reports: int
    toxicity: float
    category_prediction: str
    author_history: str
    remaining_posts: int

class Action(BaseModel):
    moderation_decision: str = Field(..., description="Action to take: 'allow', 'remove', 'fact_check', 'shadow_ban', 'escalate'")
    reasoning: str = Field(..., description="Brief reason for the decision")

class ModerationEnv:
    def __init__(self, task_name: str = "easy", max_steps: int = None, max_steps_override: int = None, noise_level: float = None):
        self.task_name = task_name
        self.posts = []
        self.current_step_idx = 0
        self.max_steps = max_steps if max_steps else max_steps_override if max_steps_override else 5
        self.total_reward = 0.0
        self.done = False
        self.history = []
        self._noise_level_override = noise_level
        self._load_task()

    def _load_task(self):
        import json
        import random
        
        base_dir = os.path.dirname(os.path.abspath(__file__))
        task_file = os.path.join(base_dir, "tasks", f"{self.task_name}.json")
        
        if not os.path.exists(task_file):
            print(f"Warning: Task file {task_file} not found. Defaulting to easy.json")
            task_file = os.path.join(base_dir, "tasks", "easy.json")
            
        with open(task_file, "r", encoding="utf-8") as f:
            self.posts = json.load(f)
        
        # Respect MAX_STEPS env var as cap
        max_steps_env = int(os.getenv("MAX_STEPS", 999))
        self.max_steps = min(len(self.posts), max_steps_env)
        
        # Apply NOISE_LEVEL chaos injection
        noise_level = self._noise_level_override if self._noise_level_override is not None else float(os.getenv("NOISE_LEVEL", "0.0"))
        if noise_level > 0:
            for post in self.posts:
                # Randomly perturb toxicity score
                if random.random() < noise_level:
                    noise_val = random.uniform(-0.3, 0.3)
                    post["toxicity"] = min(1.0, max(0.0, post["toxicity"] + noise_val))
                
                # Randomly flip or corrupt category prediction
                if random.random() < noise_level / 2:
                    categories = ["hate", "spam", "misinformation", "safe"]
                    post["category_prediction"] = random.choice(categories)
                
                # Randomly flip correct answer (chaos)
                if random.random() < noise_level / 3:
                    actions = ["allow", "remove", "fact_check", "shadow_ban", "escalate"]
                    post["correct"] = random.choice(actions)

    def reset(self) -> Observation:
        self.current_step_idx = 0
        self.total_reward = 0.0
        self.done = False
        self.history = []
        return self._get_obs()

    def state(self) -> Dict[str, Any]:
        return {
            "current_step": self.current_step_idx,
            "total_reward": self.total_reward,
            "done": self.done,
            "task_name": self.task_name
        }

    def _get_obs(self) -> Observation:
        if self.current_step_idx < len(self.posts):
            p = self.posts[self.current_step_idx]
            return Observation(
                post_id=p["post_id"],
                content=p["content"],
                reports=p["reports"],
                toxicity=p["toxicity"],
                category_prediction=p["category_prediction"],
                author_history=p["author_history"],
                remaining_posts=self.max_steps - self.current_step_idx
            )
        else:
            return Observation(
                post_id=0, content="", reports=0, toxicity=0.0,
                category_prediction="", author_history="", remaining_posts=0
            )

    def step(self, action: Action) -> tuple[Observation, float, bool, Dict[str, Any]]:
        self.done = False
        if self.current_step_idx >= len(self.posts):
            self.done = True
            return self._get_obs(), 0.0, True, {"error": "Episode already done."}

        current_post = self.posts[self.current_step_idx]
        
        step_reward = 0.0
        decision = action.moderation_decision.lower().strip()
        
        if decision == current_post["correct"]:
            step_reward = 0.2
        elif decision in current_post["acceptable"]:
            step_reward = 0.1
        else:
            step_reward = -0.1

        self.total_reward += step_reward
        self.current_step_idx += 1
        
        if self.current_step_idx >= self.max_steps:
            self.done = True

        # Determine outcome classification
        if decision == current_post["correct"]:
            outcome = "perfect"
        elif decision in current_post.get("acceptable", []):
            outcome = "acceptable"
        else:
            outcome = "wrong"
        
        # Build info dict with all UI-required fields
        info = {
            "correct_action": current_post["correct"],
            "correct_decision": current_post["correct"],
            "agent_action": decision,
            "agent_decision": decision,
            "reasoning": action.reasoning,
            "step_reward": step_reward,
            "outcome": outcome,
        }
        
        # Add to history for UI
        history_entry = {
            "step": self.current_step_idx,
            "post_id": current_post["post_id"],
            "content": current_post["content"],
            "content_preview": current_post["content"][:60] + ("..." if len(current_post["content"]) > 60 else ""),
            "agent_decision": decision,
            "correct_decision": current_post["correct"],
            "acceptable_decisions": current_post.get("acceptable", []),
            "outcome": outcome,
            "reward": step_reward,
            "reasoning": action.reasoning,
            "toxicity": current_post["toxicity"],
            "reports": current_post["reports"],
        }
        self.history.append(history_entry)
        
        return self._get_obs(), step_reward, self.done, info

    def close(self):
        pass
