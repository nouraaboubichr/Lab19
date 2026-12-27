from pathlib import Path
import yaml
root=Path(__file__).resolve().parents[1]
def load(p):return yaml.safe_load((root/p).read_text())
p=load("k8s/pv-mysql.yaml")
c=load("k8s/pvc-mysql.yaml")
assert p["spec"]["storageClassName"]==c["spec"]["storageClassName"]=="manual"
assert p["spec"]["capacity"]["storage"]==c["spec"]["resources"]["requests"]["storage"]=="10Gi"
assert p["spec"]["accessModes"]==c["spec"]["accessModes"]==["ReadWriteOnce"]
assert c["spec"]["volumeName"]==p["metadata"]["name"] and p["spec"]["persistentVolumeReclaimPolicy"]=="Retain"
print("PASS: PV pv-mysql and PVC pvc-mysql are compatible")
print("StorageClass=manual | capacity=10Gi | ReadWriteOnce | Retain")
print("Host directory:",p["spec"]["hostPath"]["path"])
d=load("k8s/mysql-deployment.yaml")["spec"]
assert d["replicas"]==1 and d["strategy"]["type"]=="Recreate"
s=d["template"]["spec"]
assert s["volumes"][0]["persistentVolumeClaim"]["claimName"]=="pvc-mysql"
assert s["containers"][0]["volumeMounts"][0]["mountPath"]=="/var/lib/mysql"
print("PASS: mysql-deploy -> pvc-mysql -> pv-mysql")
print("Mount: /var/lib/mysql")
for e in s["containers"][0]["env"]:
 if e["name"]!="MYSQL_DATABASE":
  assert e["valueFrom"]["secretKeyRef"]["name"]=="mysql-pass"
print("PASS: MySQL credentials referenced from Secret (values not displayed)")
spring=load("k8s/spring-deployment.yaml")["spec"]["template"]["spec"]["containers"][0]
assert "mysql-service:3306/demo" in spring["env"][0]["value"]
print("PASS: Spring Boot -> mysql-service:3306/demo")
assert load("exercise/pvc-dynamic.yaml")["spec"]["resources"]["requests"]["storage"]=="3Gi"
print("PASS: exercise dynamic PVC requests 3Gi")
