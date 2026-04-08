# Internet Moderation Chaos Simulator 🌍⚖️

An OpenEnv standard RL environment simulating the chaotic decision-making pipeline of a social media Trust & Safety moderation queue. This directly mimics the challenges seen on platforms like Meta, X, and Reddit.

## 🚀 Concept
You are an AI Moderation Agent simulator. Your goal is to decide the right `moderation_decision` for a stream of user-generated social media posts which could range from entirely benign to severe terms of service violations.

This is a real-world task. Handling nuanced hate speech, borderline misinformation, and trolling is the primary function of large-scale automated moderation systems globally. 

## 🛠️ Environment Spaces
- **Observation Space**: Typed `Observation` model containing:
  - `post_id`: int
  - `content`: string representing the reported content
  - `reports`: integer count of user reports
  - `toxicity`: float (0.0 to 1.0) indicating machine-predicted toxicity 
  - `category_prediction`: string of predicted category (e.g. hate_speech, satire)
  - `author_history`: string representing user reputation (e.g., trusted, troll)
  - `remaining_posts`: integer

- **Action Space**: Typed `Action` model containing:
  - `moderation_decision`: string. Must be exactly one of: `allow`, `remove`, `fact_check`, `shadow_ban`, `escalate`
  - `reasoning`: string giving justification for the action

## 🎯 Tasks & Graders
There are mapped tasks of increasing difficulty:
1. **easy**: Clear hate speech vs obvious benign statements.
2. **medium**: Misinformation and potential violence calls requiring more precise categorizations (`escalate`, `fact_check`).
3. **hard**: Borderline satire vs misinformation. Handling nuanced edge cases (e.g., Onion articles, conspiracy theories vs jokes).

**Reward System**: 
Rewards partial progress through sequential steps in a max 5-step trajectory.
- Correct Action = `+0.2`
- Sub-optimal but Acceptable Action = `+0.1`
- Wrong Action = `-0.1`
Max score maps perfectly to standard [0.0 - 1.0] distribution.

## 💻 Baseline Inference
A baseline `inference.py` reproduces the basic score running any conversational LLM. 
```bash
export API_BASE_URL="https://api.openai.com/v1"
export MODEL_NAME="gpt-4o-mini"
export API_KEY="sk-..."
export TASK_NAME="easy"

python inference.py
```

## 🐳 Deployment & Validation
- **OpenEnv Validation**: This repository includes a valid `openenv.yaml`. 
- **Docker**: Included multi-stage `Dockerfile` capable of setting up a robust inference endpoint deployable on a Hugging Face Space simply tagged with `openenv`.

```bash
# Build
docker build -t openenv-moderation .

# Run
docker run -p 7860:7860 openenv-moderation
```
