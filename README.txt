# API de Gestión Hotelera

Este proyecto consiste en una API desarrollada con Flask para la gestión de habitaciones y reservas en un hotel.

## Integrantes del grupo
- Christian Fidelio
- Fernando Rojas
- Tadeo Bodetto

## Requisitos
- Python 3.10+
- Docker 
- PostgreSQL (opcional, se monta en contenedor de Docker)
- Gunicorn (opcional, se monta en contenedor de Docker)

## Cómo ejecutar con WSGI (Gunicorn)

Ejecutar en la carpeta raiz del proyecto:
docker compose -f 'docker-compose.yml' up -d --build 

  # http://localhost:4443/

## Documentación de la API

La documentación se encuentra en el archivo `documentacion_api.pdf` ubicado en el mismo directorio del proyecto.
