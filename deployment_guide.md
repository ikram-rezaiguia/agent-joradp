# Guide de Déploiement Public & Portfolio - Agent JORADP

Pour inclure l'**Agent JORADP** dans votre portfolio et permettre à n'importe quel utilisateur ou recruteur d'essayer l'application en ligne, voici les meilleures options gratuites.

---

## ⚡ Option 1 : Lien Public Immédiat via ngrok (Le plus rapide)
Idéal pour effectuer une démonstration en direct ou partager un lien HTTPS temporaire.

1. **Lancer le backend local** :
   ```bash
   python3 backend/main.py
   ```
2. **Générer l'URL publique avec ngrok** :
   ```bash
   ngrok http 8000
   ```
3. **Partage Portfolio** : Vous obtiendrez un lien du type `https://xxxx.ngrok-free.app` que vous pouvez directement partager !

---

## 🚀 Option 2 : Déploiement Gratuit Cloud 24/7 sur Render.com
Render héberge gratuitement des API FastAPI et du contenu statique avec HTTPS automatique.

1. Créez un compte sur [Render.com](https://render.com).
2. Poussez votre code sur GitHub (`git push origin main`).
3. Sur Render, cliquez sur **New Web Service** et connectez votre dépôt `agent-joradp`.
4. Paramètres de déploiement :
   - **Environment** : `Python 3`
   - **Build Command** : `pip install -r requirements.txt`
   - **Start Command** : `python3 backend/main.py`
5. Render vous fournira un lien permanent du type : `https://agent-joradp.onrender.com`

---

## 🤗 Option 3 : Déploiement Gratuit sur Hugging Face Spaces (Spécial IA & RAG)
Hugging Face Spaces est la plateforme de référence pour exposer des démos d'IA et de RAG dans les portfolios.

1. Créez un compte sur [Hugging Face](https://huggingface.co).
2. Cliquez sur **New Space** → Choisissez le SDK **Docker** (notre `Dockerfile`).
3. Déposez les fichiers de votre projet.
4. Votre Space sera disponible publiquement avec un badge interactif à intégrer sur GitHub !
