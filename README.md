# TP — Persistance des données avec Kubernetes

## Prérequis et précautions
Minikube mono-nœud, kubectl, Docker Desktop, Python pour générer des identifiants. Java 17 / Maven facultatifs (Dockerfile multi-stage). Extraire le ZIP, ouvrir le terminal à sa racine.
```bash
minikube start
kubectl config use-context minikube
kubectl get nodes
```
hostPath est réservé au lab mono-nœud, ne garantit pas la réplication et ne limite pas physiquement la taille du disque. Utiliser une StorageClass CSI en production.

## 1. Stockage éphémère
```bash
kubectl apply -f k8s/demo-emptydir.yaml
kubectl wait --for=condition=Ready pod/demo-emptydir --timeout=120s
kubectl exec demo-emptydir -- sh -c 'echo Alice > /usr/share/nginx/html/demo.txt'
kubectl exec demo-emptydir -- cat /usr/share/nginx/html/demo.txt
kubectl delete pod demo-emptydir
kubectl apply -f k8s/demo-emptydir.yaml
kubectl wait --for=condition=Ready pod/demo-emptydir --timeout=120s
kubectl exec demo-emptydir -- ls /usr/share/nginx/html
kubectl delete pod demo-emptydir
```
Le fichier est perdu. emptyDir est éphémère et utilise le stockage du nœud par défaut.

## 2. PV et PVC statiques
```bash
kubectl apply -f k8s/pv-mysql.yaml
kubectl apply -f k8s/pvc-mysql.yaml
kubectl get pv
kubectl get pvc
kubectl describe pvc pvc-mysql
```
PV/PVC : 10Gi, manual, ReadWriteOnce, Retain. Les deux doivent être Bound. Le chemin /mnt/data/mysql est situé sur le nœud Minikube, pas nécessairement sur Windows. Utiliser un cluster de TP propre : un ancien répertoire MySQL peut contenir des identifiants différents.

## 3. Secret et Pod MySQL
```bash
python scripts/create_secrets.py
kubectl apply -f secret-mysql.yaml
kubectl describe secret mysql-pass
kubectl apply -f k8s/mysql-test.yaml
kubectl wait --for=condition=Ready pod/mysql-test --timeout=300s
kubectl exec -it mysql-test -- mysql -uroot -p
```
Saisir le mot de passe root obtenu localement en décodant le champ root-password de votre secret dans un environnement privé (ne pas le capturer ou le publier). Autre option : utiliser le compte appuser et sa valeur password pour travailler dans demo.
Dans le client mysql : CREATE DATABASE IF NOT EXISTS testdb; SHOW DATABASES; exit;
```bash
kubectl delete pod mysql-test
kubectl apply -f k8s/mysql-test.yaml
kubectl wait --for=condition=Ready pod/mysql-test --timeout=300s
kubectl exec -it mysql-test -- mysql -uroot -p
```
Exécuter SHOW DATABASES; : testdb reste présente. Puis exit; et kubectl delete pod mysql-test avant le Deployment. Ne jamais monter le même volume MySQL dans deux Pods simultanément.

## 4. MySQL Deployment et API Spring Boot
```bash
kubectl apply -f k8s/mysql-deployment.yaml -f k8s/mysql-service.yaml
kubectl rollout status deployment/mysql-deploy --timeout=300s
docker build -t spring-demo:1.0 .
minikube image load spring-demo:1.0
kubectl apply -f k8s/spring-deployment.yaml -f k8s/spring-service.yaml
kubectl rollout status deployment/spring-demo --timeout=300s
kubectl port-forward svc/spring-service 8080:80
```
Dans un autre terminal (Bash) :
```bash
curl -X POST http://localhost:8080/users -H 'Content-Type: application/json' -d '{"name":"Alice"}'
curl http://localhost:8080/users
```
Sous Windows, utiliser Postman : POST /users avec Body raw JSON {"name":"Alice"}, puis GET /users.
Le compte appuser est utilisé au lieu de root, via Secret. L'API Spring Data JPA crée la table app_users.

## 5. Tester la persistance
Quitter port-forward (Ctrl+C).
```bash
kubectl delete pod -l app=spring-demo
kubectl rollout status deployment/spring-demo --timeout=300s
kubectl delete pod -l app=mysql
kubectl rollout status deployment/mysql-deploy --timeout=300s
kubectl get pods,pvc
kubectl port-forward svc/spring-service 8080:80
```
Refaire GET /users ; Alice doit rester présente après redémarrage de l'application et de MySQL. Attendre que les nouveaux Pods soient Ready (kubectl get pods -w) si nécessaire. Ne pas supprimer le PVC.

## 6. Exercice dynamique
```bash
kubectl get storageclass
kubectl apply -f exercise/pvc-dynamic.yaml
kubectl apply -f exercise/mysql-dynamic.yaml
kubectl rollout status deployment/mysql-dynamic --timeout=300s
kubectl get pvc,pv
kubectl exec -it deployment/mysql-dynamic -- mysql -uappuser -p demo
```
Le PVC dynamique demande 3Gi à standard. Minikube crée généralement cette StorageClass ; si elle ne figure pas dans la liste, utiliser une classe disponible. Le fichier exercise/storageclass-example.yaml est une alternative pour Minikube hostpath uniquement ; modifier storageClassName du PVC en lab-hostpath si vous l'appliquez. Ne pas recréer une classe standard existante.
Exécuter les instructions d'exercise/products.sql dans le client SQL, puis quitter. Supprimer le Pod (kubectl delete pod -l app=mysql-dynamic), attendre son remplacement, reconnecter et faire SELECT * FROM products; les deux produits restent présents.
 
## 7. Nettoyage
Supprimer les Deployments/Services sans supprimer immédiatement les PVC :
```bash
kubectl delete -f k8s/spring-deployment.yaml -f k8s/spring-service.yaml
kubectl delete -f k8s/mysql-deployment.yaml -f k8s/mysql-service.yaml
kubectl delete -f exercise/mysql-dynamic.yaml --ignore-not-found
```
Après sauvegarde et uniquement si les données ne sont plus nécessaires, supprimer pvc-mysql et pvc-dynamic, puis pv-mysql et mysql-pass. Retain conserve le répertoire du PV statique ; la suppression du PVC dynamique peut détruire ses données selon la politique de la classe. Ne pas supprimer une StorageClass partagée.
 
## 8. Vérifications locales
```bash
python -m pip install pyyaml
python scripts/check_manifests.py
python scripts/persistence_demo.py
```
Les contrôles YAML vérifient les relations PV/PVC. Le test SQLite exécute une écriture et des lectures dans des processus distincts sur un fichier persistant, puis compare avec un dossier supprimé. Ce n'est pas un test MySQL/Kubernetes. Docker, Maven et Kubernetes ne sont pas disponibles dans l'environnement de préparation ; la connexion MySQL et la persistance réelle sur le cluster restent à tester.
