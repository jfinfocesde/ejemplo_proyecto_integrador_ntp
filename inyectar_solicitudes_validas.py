import requests
import random
import time

# --- Configuración ---
BASE_URL = "https://pi-deploy-ouni.onrender.com"
AUTH = ("admin", "admin123")

def get_data(endpoint):
    try:
        response = requests.get(f"{BASE_URL}{endpoint}", auth=AUTH)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []

def post_request(mascota_id, adoptante_id):
    data = {
        "mascotaId": mascota_id,
        "adoptanteId": adoptante_id
    }
    try:
        response = requests.post(f"{BASE_URL}/api/solicitudes", json=data, auth=AUTH)
        if response.status_code in [200, 201]:
            print(f"✅ Solicitud creada: Mascota {mascota_id} -> Adoptante {adoptante_id}")
            return True
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"🔥 Error de conexión: {e}")
        return False

def inyectar_solicitudes_validas(n=60):
    print("--- Obteniendo datos válidos de la API ---")
    
    # Obtener mascotas disponibles
    todas_mascotas = get_data("/api/mascotas")
    mascotas_disponibles = [m['id'] for m in todas_mascotas if m.get('estado') == 'DISPONIBLE']
    
    # Obtener adoptantes válidos (edad > 18)
    todos_adoptantes = get_data("/api/adoptantes")
    adoptantes_validos = [a['id'] for a in todos_adoptantes if a.get('edad', 0) > 18]
    
    if not mascotas_disponibles:
        print("⚠️ No hay mascotas DISPONIBLES. Intenta inyectar más mascotas primero.")
        return
    
    if not adoptantes_validos:
        print("⚠️ No hay adoptantes mayores de 18 años.")
        return

    print(f"Encontradas {len(mascotas_disponibles)} mascotas disponibles y {len(adoptantes_validos)} adoptantes válidos.")
    print(f"Iniciando inyección de {n} solicitudes...")

    exitos = 0
    for i in range(n):
        m_id = random.choice(mascotas_disponibles)
        a_id = random.choice(adoptantes_validos)
        
        if post_request(m_id, a_id):
            exitos += 1
        
        # Pequeño delay para no saturar el servidor
        if (i + 1) % 10 == 0:
            time.sleep(1)

    print(f"--- Proceso Finalizado: {exitos}/{n} solicitudes exitosas ---")

if __name__ == "__main__":
    inyectar_solicitudes_validas(60)
