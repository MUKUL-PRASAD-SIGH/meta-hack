# 🏆 Hackathon Round 1: Submission Guide & Remaining Steps

We have successfully built the **Internet Moderation Chaos Simulator** exactly to spec! Here is a high-level view of our current status and the concrete steps you need to take before the deadline (April 8th, 11:59 PM).

---

## ✅ What We Built (Currently Finished)

1. **OpenEnv Spec Compliance**: 
   - We have fully typed Pydantic models for `Observation` and `Action`.
   - Our `ModerationEnv` class fully implements the `step()`, `reset()`, and `state()` pipeline.
   - We have a valid `openenv.yaml` that exposes this entrypoint and properly documents the 3 tasks (`easy`, `medium`, `hard`).
   
2. **Deterministic Task Graders**:
   - We wrote strict, reward-based logic bounding all progression from 0.0 to 1.0 (with structured partial rewards `+0.2`, `+0.1`, `-0.1`).
   
3. **Containerization**:
   - A multi-stage `Dockerfile` exposes port `7860`, natively supporting the `openenv serve` requirement.
   
4. **Baseline Inference (`inference.py`)**:
   - Formatted perfectly in the root directory.
   - Reads the mandated API endpoints (`API_BASE_URL`, `MODEL_NAME`, `HF_TOKEN`).
   - Replicates the strict stdout parsing format (`[START]...`, `[STEP]...`, `[END]...`).

---

## 🚀 What Is Left For You To Do (Submission Workflow)

Right now, you have the code pushed to your GitHub repository. The judges' automated scripts will evaluate a live server, not just your GitHub files.

### Step 1: Deploy to Hugging Face Spaces (BABY STEPS)

The judges require the code to be hosted and running on a platform called Hugging Face Spaces. Instead of complicating it with GitHub linking, we will just upload the files directly. Here is exactly what you need to click, step-by-step:

**Part A: Creating the Space**
1. Open your web browser and go to: [https://huggingface.co/spaces](https://huggingface.co/spaces)
2. Log in to your Hugging Face account (or create one for free if you don't have one).
3. In the top right corner, click on the yellow button that says **Create new Space**.
4. **Space name**: Type `Internet-Moderation-Simulator` (or any name you like).
5. **License**: Click the dropdown and select **MIT**.
6. **Select the Space SDK**: Look for the **Docker** option and click it.
7. **Docker Template**: Choose the **Blank** option.
8. Leave the "Space Hardware" as the default free option.
9. Click the yellow **Create Space** button at the bottom of the page.

**Part B: Uploading our Code**
Now we just need to put the files we built into this Space.
1. On your newly created Space's page, look near the top left and click on the **Files** tab.
2. Click the button that says **+ Add file** and choose **Upload file(s)** from the dropdown.
3. A grey drag-and-drop box will appear. Open your file explorer, go to your `Desktop/PROJECTS/META-HACK` folder, and drag ALL of these files/folders into that box:
   - `env.py`
   - `inference.py`
   - `openenv.yaml`
   - `pyproject.toml` (NEW/UPDATED)
   - `uv.lock` (NEW)
   - `requirements.txt`
   - `Dockerfile`
   - `README.md`
   - The entire `server` folder (NEW: contains `app.py`). Note: make sure the old `app.py` is removed if it previously existed on Hugging Face.
   - The entire `tasks` folder (which contains `easy.json`, `medium.json`, and `hard.json`).
4. Scroll down to the "Commit changes to main" box, type "Multi-mode deployment updates" in the message box, and click the **Commit changes to main** button.
5. Hugging Face will automatically read the `Dockerfile` and start building the server! You will see a status badge at the top change to "Building", and eventually it will turn into a green "Running".

**Part C: Adding the `openenv` Tag (THE MOST CRITICAL STEP!!)**
The judges use an automated robot to search Hugging Face for the specific word `openenv`. If your space doesn't have this tag on it, they won't even find your project to evaluate it.
1. At the top of your Hugging Face space page (near the right side), click the **Settings** gear icon tab.
2. Scroll down until you see the **Description & Tags** section.
3. Look for the search bar under "Tags". Click it and type exactly: `openenv` (all lowercase, no spaces).
4. Press `Enter` or click the tag to add it. 
5. The tag should now appear as a clickable pill on your space. You are perfectly set up for the judges!

### Step 2: Validate the Environment Locally
You should ensure the OpenEnv scripts pass automated checks before you submit your form.

1. Install openenv-core (if you haven't):
   ```bash
   pip install openenv-core
   ```
2. Run the validator tool locally:
   ```bash
   openenv validate
   ```
   *(Ensure it outputs a success message for your models and YAML entry points).*

### Step 3: Run the Pre-Validation Bash Script (Optional but Recommended)
The contest provided a curl script to verify your HF Space automatically. 
In a terminal, run:
```bash
curl -fsSL https://raw.githubusercontent.com/<owner>/<repo>/main/scripts/validate-submission.sh | bash -s -- <your-huggingface-space-url> .
```

### Step 4: Submit the Assessment
Once your Hugging Face space is live, returns a `200` ping, and has the `openenv` tag:
1. Return to the hackathon portal.
2. Only the **Team Leader** (Sunidhi Shree) can make the final submission.
3. Fill out the application form with your Team details and insert the link to your Hugging Face Space.
4. Ensure submission happens **before April 8th, 11:59 PM**.

---

## 🎯 Final Checklist Reminder
- [x] Must simulate a real-world task.
- [x] Implement full OpenEnv spec.
- [x] Minimum 3 tasks with agent graders.
- [x] Meaningful reward function with partial progress signals.
- [x] Baseline inference script reproducing scores.
- [ ] Deploy to Hugging Face Spaces + working Dockerfile.
- [ ] Space correctly tagged as `openenv`.
- [x] README with instructions and setup.
- [x] Multi-mode deployment refactoring completed (server entrypoint, dependencies, uv.lock).
