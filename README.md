# Introduction à la Communication entre Environnements Docker
## Monitoring & API Inter-Container Network
Ce projet utilise deux environnements Docker distincts : une API FastAPI et Uptime Kuma. Ce guide explique comment les faire communiquer via un réseau Docker partagé pour éviter l'usage d'adresses IP fixes.

### Architecture du Réseau
Les deux services tournent dans des conteneurs séparés issus de fichiers `docker-compose` différents. 
Ils communiquent via un pont (bridge) nommé `monitoring-network`.

* Service API : Accessible en interne via `http://app:8000`

* Service Monitoring : Interface accessible via `http://localhost:3001`

### Installation et Lancement
1. Création du réseau (Indispensable)
Avant de lancer les conteneurs, le réseau doit exister dans l'espace Docker :
```bash
docker network create monitoring-network
```
*Note : Si le réseau existe déjà, passez à l'étape suivante.*

2. Lancement de l'API FastAPI
Allez dans le dossier contenant `docker-compose.api.yml` :
```bash
docker compose -f docker-compose.api.yml up -d --build
```

3. Lancement d'Uptime Kuma
Allez dans le dossier contenant `docker-compose.uptime.yml` :
```bash
docker compose -f docker-compose.uptime.yml up -d
```

### Configuration d'Uptime Kuma
Pour recevoir des notifications lorsque votre API ou un site est "DOWN", suivez ces étapes dans l'interface d'Uptime Kuma :

1. Accédez à http://localhost:3001.
2. Allez dans Paramètres > Notifications > Ajouter une notification.
3. Type de notification : Webhook.
4. URL du Webhook : http://app:8000/votre-route-webhook
    💡 Important : Utilisez app (le nom du service défini dans le YAML) et non localhost, car Kuma doit chercher le conteneur voisin.
5. Méthode : POST.

### Test de communication
Pour vérifier que le conteneur Uptime Kuma "voit" bien votre API, lancez cette commande de test :
```bash
docker exec -it uptime-kuma curl http://app:8000/
```
Si vous recevez une réponse de votre API, la configuration est correcte.

### Code de l'API (FastAPI)
Voici l'implémentation minimale recommandée pour éviter les erreurs 400 (sans validation Pydantic stricte) :
```python
import sys

from fastapi import FastAPI
from loguru import logger

logger.remove()
logger.add(
    sys.stdout,
    level="INFO",
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> - {level} - {message}",
)

app = FastAPI()


@app.get("/")
async def read_root():
    logger.info("gets sur route main")
    return {"message": "Main de l'API"}


@app.get("/health")
async def health_check():
    logger.debug("get sur route health sonde uptime kuma")
    return {"status": "OK", "message": "API is running"}
```

### Dépannage
* Erreur 400 : Vérifiez que votre API renvoie bien une réponse JSON et que la route `/health` accepte les requêtes POST.
* Erreur de connexion : Vérifiez que les deux fichiers `docker-compose` ont bien la section `networks` avec `external: true.`