#!/usr/bin/env bash
cd "$(dirname "$0")"
if [ -z "$OPENAI_API_KEY" ]; then
  echo "ERROR: OPENAI_API_KEY not found. Add the Codespaces secrets, then restart this codespace."
  exit 1
fi
docker rm -f aurora-backend aurora-frontend >/dev/null 2>&1
echo "Step 1/4: Building backend (5-10 minutes)..."
docker build -q -t aurora-backend ./backend || { echo "Backend build failed"; exit 1; }
docker run -d --name aurora-backend --network host -e OPENAI_API_KEY -e OPENAI_API_BASE aurora-backend >/dev/null
echo "Step 2/4: Building frontend..."
docker build -q -t aurora-frontend ./frontend || { echo "Frontend build failed"; exit 1; }
docker run -d --name aurora-frontend --network host aurora-frontend >/dev/null
echo "Step 3/4: Waiting for the backend..."
for i in $(seq 1 60); do curl -s http://localhost:7860/ >/dev/null && break; sleep 5; done
curl -s http://localhost:7860/ || { echo "Backend not responding:"; docker logs --tail 30 aurora-backend; exit 1; }
echo
echo "Step 4/4: Making ports public..."
sleep 5
gh codespace ports visibility 7860:public 8501:public -c "$CODESPACE_NAME" >/dev/null 2>&1 \
  && echo "Ports are public." \
  || echo "Open the PORTS tab, right-click 7860 and 8501 > Port Visibility > Public."
DOMAIN=${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}
echo "=================== DONE ==================="
echo "Backend URL (paste into Colab): https://${CODESPACE_NAME}-7860.${DOMAIN}"
echo "Staff UI (open in browser):     https://${CODESPACE_NAME}-8501.${DOMAIN}"
