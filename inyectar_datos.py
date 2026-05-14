import requests
import random
import time

# --- Configuración ---
BASE_URL = "https://pi-deploy-ouni.onrender.com"
AUTH = ("admin", "admin123")

# --- Datos para Generación ---
NOMBRES_MASCOTAS = ["Rex", "Toby", "Luna", "Molly", "Simba", "Nala", "Coco", "Bella", "Max", "Daisy", 
                    "Rocky", "Lucy", "Bruno", "Lola", "Kira", "Zeus", "Thor", "Maya", "Pipo", "Bimba"]
ESPECIES = ["PERRO", "GATO", "CONEJO", "AVE"]
TAMANOS = ["PEQUENO", "MEDIANO", "GRANDE"]
ESTADOS_MASCOTA = ["DISPONIBLE", "EN_PROCESO", "ADOPTADO"]

NOMBRES_PERSONAS = ["Juan Perez", "Maria Garcia", "Carlos Lopez", "Ana Martinez", "Luis Rodriguez", 
                    "Elena Sanchez", "Pedro Gomez", "Sofia Diaz", "Diego Ruiz", "Laura Hernandez",
                    "Andres Castro", "Paula Ortiz", "Miguel Silva", "Valentina Morales", "Jose Torres"]

# --- Funciones de Inyección ---
def post_data(endpoint, data):
    try:
        response = requests.post(f"{BASE_URL}{endpoint}", json=data, auth=AUTH)
        if response.status_code in [200, 201]:
            return response.json()
        else:
            print(f"Error en {endpoint}: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Error de conexión: {e}")
        return None

def get_ids(endpoint):
    try:
        response = requests.get(f"{BASE_URL}{endpoint}", auth=AUTH)
        if response.status_code == 200:
            return [item['id'] for item in response.json()]
        return []
    except:
        return []

def inyectar_mascotas(n=20):
    print(f"Inyectando {n} mascotas...")
    for _ in range(n):
        data = {
            "nombre": f"{random.choice(NOMBRES_MASCOTAS)} {random.randint(1, 100)}",
            "especie": random.choice(ESPECIES),
            "edad": random.randint(1, 15),
            "tamano": random.choice(TAMANOS),
            "estado": random.choice(ESTADOS_MASCOTA)
        }
        post_data("/api/mascotas", data)
    print("Mascotas inyectadas.")

def inyectar_adoptantes(n=15):
    print(f"Inyectando {n} adoptantes...")
    for _ in range(n):
        data = {
            "nombre": random.choice(NOMBRES_PERSONAS),
            "identificacion": str(random.randint(1000000, 99999999)),
            "edad": random.randint(18, 70),
            "tienePatio": random.choice([True, False])
        }
        post_data("/api/adoptantes", data)
    print("Adoptantes inyectados.")

def inyectar_solicitudes(n=10):
    mascota_ids = get_ids("/api/mascotas")
    adoptante_ids = get_ids("/api/adoptantes")
    
    if not mascota_ids or not adoptante_ids:
        print("Error: No hay mascotas o adoptantes para crear solicitudes.")
        return

    print(f"Inyectando {n} solicitudes...")
    for _ in range(n):
        data = {
            "mascotaId": random.choice(mascota_ids),
            "adoptanteId": random.choice(adoptante_ids)
        }
        # Nota: La API crea las solicitudes con estado PENDIENTE por defecto
        post_data("/api/solicitudes", data)
    print("Solicitudes inyectadas.")

# --- Ejecución ---
if __name__ == "__main__":
    print("--- Iniciando Inyección Masiva de Datos ---")
    inyectar_mascotas(100)     # Crear 100 mascotas
    inyectar_adoptantes(50)    # Crear 50 adoptantes
    time.sleep(2)              # Esperar un poco para que la DB se actualice
    inyectar_solicitudes(60)   # Crear 60 solicitudes
    print("--- Proceso Finalizado con Éxito ---")
