# 🚀 Deployment Guide: Talking Rabbitt

When you are ready to share the Talking Rabbitt MVP with stakeholders, you have three main deployment options ranging from free/instant to enterprise-grade.

## Option 1: Streamlit Community Cloud (Best for MVP Demo - FREE)

This is the absolute best way to deploy a portfolio project or an MVP to show stakeholders. It is free, managed by Streamlit, and updates automatically when you push to GitHub.

**Steps:**
1. Upload your entire `talking-rabbitt` folder to a public (or private) GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and create a free account.
3. Click **"New app"** and authorize your GitHub account.
4. Select your repository, the branch (e.g., `main`), and the main file path (`app.py`).
5. In the "Advanced Settings", add any required secrets (though for this MVP, users enter the API key in the UI, so no secrets are strictly needed).
6. Click **Deploy**. In 2-3 minutes, you will have a live, shareable URL!

*Pros: Free, instant CI/CD from GitHub, zero server management.*
*Cons: App goes to sleep if no one uses it for a few days (you just have to click "wake up" to restart it).*

---

## Option 2: Render or Railway (Best for Always-On MVP - ~$5/mo)

If you need the app to NEVER go to sleep and be instantly ready for a stakeholder at any moment, use a modern PaaS (Platform as a Service) like Render or Railway.

**Steps (Render):**
1. Ensure your code is on GitHub.
2. Go to [Render.com](https://render.com/) and create an account.
3. Click **New +** -> **Web Service**.
4. Connect your GitHub repository.
5. Setup:
   - Environment: `Python` 
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `streamlit run app.py --server.port $PORT`
6. Select the $5/mo or $7/mo plan and click Deploy.

*Pros: Always awake, custom domains available, very stable.*
*Cons: Costs a few dollars a month.*

---

## Option 3: AWS / GCP / Azure (Best for Enterprise Production)

If Meesho (or another target client) actually buys the software, they will want it deployed securely within their own cloud environment (Virtual Private Cloud) to ensure data privacy.

**Steps (Conceptual):**
1. "Dockerize" the application by wrapping `app.py`, `analytics.py`, `styles.py`, and `requirements.txt` into a Docker image.
2. Deploy the container using a managed service like AWS Fargate, Google Cloud Run, or Azure Container Apps.
3. Put the application behind a corporate VPN or SSO (Single Sign-On like Okta) so only authorized employees can access it.
4. Connect the application directly to their Snowflake or Redshift data warehouse instead of using CSV uploads.

*Pros: Maximum security, scalable, integrates with enterprise data.*
*Cons: Requires DevOps knowledge, highest cost.*

---

### Suggested Approach for Your Challenge Pitch
When presenting, you should say:
> *"For this MVP, the prototype is hosted on **Streamlit Cloud** for rapid iteration. However, for the enterprise rollout at a company like Meesho, we will containerize the application and deploy it via **AWS Fargate** within your own secure VPC, integrated directly with your Okta SSO to ensure complete data security."*
