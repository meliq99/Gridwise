# Electric Meter Simulator - Frontend

## Descripción General

Aplicación web interactiva para simular y gestionar medidores eléctricos inteligentes. Permite crear dispositivos, programar algoritmos de consumo, visualizar estadísticas en tiempo real y controlar todo a través de una conexión MQTT.

## 🎯 Funcionalidad Principal

- **Dashboard Energético**: Gráficos y estadísticas de consumo en tiempo real.
- **Gestión de Dispositivos**: Crear, editar, listar y eliminar dispositivos conectados con validación.
- **Algoritmos de Scheduling**: Programar y editar algoritmos para simular patrones de consumo.
- **Monitoreo en Vivo**: Conexión MQTT para actualizar datos en tiempo real.
- **Interfaz Drag & Drop**: Arrastrar dispositivos para organizar la simulación.
- **Editor de Código**: CodeMirror integrado para editar scripts de algoritmos.

---

## 🛠️ Stack Tecnológico

### Frontend & Rendering
- **React 19** - Framework UI
- **TypeScript** - Tipado estático
- **Vite** - Build tool ultrarrápido

### Routing & Estado
- **@tanstack/react-router** - Enrutamiento moderno
- **Zustand** - Gestión de estado global (stores)
- **@tanstack/react-query** - Gestión de datos/caché

### UI & Estilos
- **Tailwind CSS 4** - Utilidades CSS
- **Radix UI** - Componentes accesibles sin estilos
- **Lucide React** - Iconos SVG
- **Framer Motion** - Animaciones fluidas

### Formularios & Validación
- **react-hook-form** - Gestión eficiente de formularios
- **Zod** - Validación de esquemas TypeScript

### Visualización de Datos
- **Chart.js + react-chartjs-2** - Gráficos versátiles
- **Recharts** - Gráficos React
- **@tanstack/react-table** - Tablas complejas

### Interactividad
- **react-dnd** - Drag & Drop
- **CodeMirror** - Editor de código integrado
- **react-toastify** - Notificaciones toast

### Comunicación
- **Axios** - Cliente HTTP
- **MQTT (mqtt@5.11.0)** - Protocolo IoT para mensajería en tiempo real

### Desarrollo
- **ESLint + Biome** - Linting y formateo
- **TailwindCSS Vite Plugin** - Compilación optimizada

---

## 📊 Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND REACT APP                       │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────┐         ┌──────────────────┐          │
│  │   Dashboard      │         │   Devices Page   │          │
│  │  (Stats/Graphs)  │         │  (CRUD + Table)  │          │
│  └────────┬─────────┘         └────────┬─────────┘          │
│           │                            │                    │
│  ┌────────────────────────────────────────────┐             │
│  │    TanStack Router (Routing)               │             │
│  └────────────────────────────────────────────┘             │
│           │                    │                            │
│  ┌─────────────────┐  ┌─────────────────┐                  │
│  │ Zustand Stores  │  │ React Query     │                  │
│  │ (Global State)  │  │ (Data Fetching) │                  │
│  └────────┬────────┘  └────────┬────────┘                  │
│           │                    │                            │
│  ┌────────────────────────────────────────────┐             │
│  │        Axios + MQTT Client                 │             │
│  │  (HTTP & Real-time Communication)          │             │
│  └────────────────────────────────────────────┘             │
│           │                                                 │
└───────────┼─────────────────────────────────────────────────┘
            │
     ┌──────┴──────┐
     │   Backend   │
     │   API REST  │
     │   + MQTT    │
     │   Server    │
     └─────────────┘
```

---

## 📁 Estructura de Carpetas

```
electric_meter/
├── src/
│   ├── components/          # UI components reutilizables
│   ├── features/
│   │   ├── algorithms/      # Gestión de algoritmos
│   │   ├── devices/         # Gestión de dispositivos
│   │   ├── dashboard/       # Dashboard y gráficos
│   │   ├── electric-meter/  # Medidor eléctrico
│   │   └── device-palette/  # Paleta drag & drop
│   ├── hooks/               # Custom hooks (queries, mutations, MQTT)
│   ├── stores/              # Zustand stores
│   ├── routes/              # Definición de rutas
│   ├── types/               # Tipos TypeScript
│   └── lib/                 # Utilitarios (API, helpers)
├── vite.config.ts           # Configuración Vite
├── tsconfig.json            # Configuración TypeScript
├── tailwind.config.js       # Tailwind CSS
├── eslint.config.js         # ESLint
└── package.json             # Dependencias
```

---

## 🚀 Cómo Ejecutar

### Requisitos
- Node.js 18+
- npm o pnpm

### Pasos
```bash
# 1. Navegar a la carpeta del proyecto
cd electric_meter

# 2. Instalar dependencias
npm install

# 3. Iniciar servidor de desarrollo
npm run dev

# 4. Abrir en navegador
# → http://localhost:5173 (por defecto Vite)
```

### Comandos Disponibles
```bash
npm run dev       # Servidor de desarrollo
npm run build     # Build para producción
npm run lint      # Ejecutar linting
npm run preview   # Preview del build
```

---

## 🔌 Configuración MQTT

La aplicación se conecta a un servidor MQTT para comunicación en tiempo real. Verifica que:
- El servidor MQTT esté ejecutándose (ej: mosquitto, CloudMQTT)
- Las credenciales estén configuradas en los hooks/variables de entorno
- Los tópicos coincidan entre frontend y backend

---

## 📝 Características Clave

| Característica | Descripción |
|---|---|
| **Real-time Updates** | Conexión MQTT para datos en vivo |
| **Drag & Drop** | Reordenar dispositivos intuitivamente |
| **Validación en Formularios** | Zod + react-hook-form |
| **Gráficos Interactivos** | Chart.js y Recharts |
| **Edición de Código** | CodeMirror para scripts Python |
| **Notificaciones** | Toast con react-toastify |
| **Responsive Design** | Tailwind CSS mobile-first |
| **Type Safety** | TypeScript en toda la app |

---

## 🔄 Flujo de Datos

1. **Usuario interactúa con UI** → React components
2. **Formularios validados** → Zod + react-hook-form
3. **Mutaciones enviadas** → Axios al backend
4. **Datos almacenados** → Zustand (global) + React Query (cache)
5. **Actualizaciones en vivo** → MQTT subscriptions
6. **Re-render automático** → React detecta cambios

---

## 📚 Próximos Pasos (Sugerencias)

- [ ] Agregar tests unitarios (Vitest)
- [ ] Implementar PWA (offline support)
- [ ] Mejorar performance con React.memo y Suspense
- [ ] Agregar más análisis de consumo (predicción, comparativas)
- [ ] Mejorar UX/UI con más animaciones

---

**Desarrollado para Tesis Frontend | React 19 + TypeScript + Vite**
