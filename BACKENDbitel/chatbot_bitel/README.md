# ChatBot Bitel — Backend Python
## Fase 1: API REST + GPT + MySQL

---

## 📁 Estructura del proyecto

```
chatbot_bitel/
├── app.py                          ← Punto de entrada
├── requirements.txt
├── .env.example                    ← Copiar a .env y llenar
│
├── config/
│   ├── config.py                   ← Variables de entorno
│   └── database.py                 ← DatabaseManager (Singleton)
│
└── app/
    ├── models/
    │   └── models.py               ← Tablas SQLAlchemy (= Entidades ER)
    │
    ├── repositories/
    │   ├── base_repository.py      ← BaseRepository<T>
    │   └── repositories.py        ← Un repo por cada entidad
    │
    ├── services/
    │   ├── ia_service.py           ← GPT + detección de intención
    │   ├── auth_service.py         ← JWT + bcrypt
    │   ├── chat_service.py         ← Flujo del chat
    │   ├── usuario_service.py      ← Datos del usuario
    │   └── services.py             ← Queja, Pago, Metrica
    │
    ├── controllers/
    │   ├── auth_controller.py      ← /api/auth/*
    │   └── controllers.py         ← /api/chat, /api/usuario, etc.
    │
    └── middleware/
        └── auth_middleware.py      ← JWT decorator + Logger
```

---

## ⚙️ Instalación en VS Code

```bash
# 1. Crear entorno virtual
python -m venv venv

# 2. Activar (Windows)
venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Copiar y configurar variables de entorno
cp .env.example .env
# → Editar .env con tu API key de OpenAI y datos de MySQL

# 5. Correr el servidor
python app.py
```

---

## 🔌 Endpoints disponibles

| Método | URL | Descripción | Auth |
|--------|-----|-------------|------|
| POST | /api/auth/login | Login con teléfono + password | ❌ |
| POST | /api/auth/logout | Cerrar sesión | ✅ |
| GET  | /api/auth/me | Datos del usuario autenticado | ✅ |
| POST | /api/chat/nueva | Nueva conversación | ✅ |
| POST | /api/chat/mensaje | Enviar mensaje al bot | ✅ |
| GET  | /api/chat/{id}/historial | Historial de mensajes | ✅ |
| POST | /api/chat/{id}/cerrar | Cerrar conversación | ✅ |
| GET  | /api/usuario/perfil | Ver perfil | ✅ |
| GET  | /api/usuario/saldo | Ver saldo/plan | ✅ |
| PUT  | /api/usuario/perfil | Actualizar perfil | ✅ |
| POST | /api/quejas/ | Registrar queja | ✅ |
| GET  | /api/quejas/ | Mis quejas | ✅ |
| POST | /api/pagos/ | Crear pago | ✅ |
| GET  | /api/pagos/ | Mis pagos | ✅ |
| GET  | /api/metricas/dashboard | KPIs globales | ✅ |
| GET  | /api/health | Estado del servidor | ❌ |

---

## 🔜 Fase 2 (pendiente)
- Entrenamiento del modelo ANN con TensorFlow/Keras
- Reemplazar `detect_intent_keywords()` por predicción ANN
- Carga de documentación de Bitel al dataset
- Dataset y CasoSimulado controllers
