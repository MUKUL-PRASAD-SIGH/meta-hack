import sys
import os
import uvicorn
from fastapi import FastAPI

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from env import ModerationEnv, Action

app = FastAPI(title="Internet Moderation Simulator")
env_instance = None

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Environment is ready. Use /reset to begin."}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/reset")
@app.get("/reset")
def reset(task_name: str = "easy"):
    global env_instance
    env_instance = ModerationEnv(task_name=task_name)
    obs = env_instance.reset()
    return obs

@app.post("/step")
def step(action: Action):
    global env_instance
    if env_instance is None:
        return {"error": "Environment not initialized. Call /reset first."}
    
    obs, reward, done, info = env_instance.step(action)
    return {
        "observation": obs,
        "reward": reward,
        "done": done,
        "info": info
    }

@app.get("/state")
def state():
    global env_instance
    if env_instance is None:
        return {"error": "Environment not initialized. Call /reset first."}
    return env_instance.state()

def main():
    uvicorn.run("server.app:app", host="0.0.0.0", port=8000)

if __name__ == "__main__":
    main()
