# Proyecto Final Docker - Equipo 2: Inventario de productos

Estudiantes: Valerie Delgado, José Martí, Abdiel Nieto, Fernando Palma

Aplicación web (Flask) con base de datos MariaDB, desplegada con Docker Compose
sobre Ubuntu Server 24.04. Permite registrar y listar productos
(SKU, nombre, categoría y cantidad).

## Requisitos
- Ubuntu Server 24.04 con Docker Engine y el plugin Compose (repositorio oficial apt, no snap)
- Usuario en el grupo `docker`

## Levantar el sistema desde cero
```bash
git clone https://github.com/abdielnietonn/proyecto-docker-equipo2
cd proyecto-docker-equipo2
cp .env.example .env
docker compose build
docker compose up -d
docker compose ps
```
Abrir en el navegador: http://IP_DE_LA_VM:8080

## Verificar
```bash
docker compose logs
docker network ls
docker volume ls
```

## Detener
```bash
docker compose down
```
No usar `docker compose down -v`: elimina el volumen y se pierden los datos.

## Estructura
- `app/`: código Flask y `requirements.txt`
- `Dockerfile`: imagen de la aplicación web
- `compose.yaml`: servicios `web` y `db`, red interna y volumen nombrado `datos_db`
- `.env.example`: plantilla de variables (valores ficticios)
- `db/`: script `init.sql` que crea la tabla.
