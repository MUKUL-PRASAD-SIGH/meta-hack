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
    def __init__(self, task_name: str = "easy"):
        self.task_name = task_name
        self.posts = []
        self.current_step_idx = 0
        self.max_steps = 5
        self.total_reward = 0.0
        self.done = False
        self._load_task()

    def _load_task(self):
        import json
        import os
        base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Look directly in the root directory since they were uploaded flat
        task_file = os.path.join(base_dir, f"{self.task_name}.json")
        
        if not os.path.exists(task_file):
            print(f"Warning: Task file {task_file} not found. Defaulting to easy.json")
            task_file = os.path.join(base_dir, "easy.json")
            
        with open(task_file, "r", encoding="utf-8") as f:
            self.posts = json.load(f)
            
        self.max_steps = len(self.posts)

    def reset(self) -> Observation:
        self.current_step_idx = 0
        self.total_reward = 0.0
        self.done = False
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
            step_reward = 0.198
        elif decision in current_post["acceptable"]:
            step_reward = 0.1
        else:
            step_reward = 0.002

        self.total_reward += step_reward
        self.current_step_idx += 1
        
        if self.current_step_idx >= self.max_steps:
            self.done = True

        info = {
            "correct_action": current_post["correct"],
            "agent_action": decision,
            "reasoning": action.reasoning,
            "step_reward": step_reward
        }
        
        return self._get_obs(), step_reward, self.done, info

    def close(self):
        pass
