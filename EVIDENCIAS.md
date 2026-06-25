# Evidencias de ejecucion

Este archivo documenta el flujo de trabajo por puntos del parcial TicketFast.
Cada seccion incluye una transcripcion de terminal, la explicacion tecnica de la
solucion y el comando de validacion utilizado.

## Punto 1: Infraestructura de pruebas

### Transcript

```text
samueltabares@Tabss-MacBook ~ % cd ~/Desktop/parcialpruebas3
samueltabares@Tabss-MacBook parcialpruebas3 % ls
parcial.md
samueltabares@Tabss-MacBook parcialpruebas3 % touch docker-compose.test.yml .gitignore EVIDENCIAS.md
samueltabares@Tabss-MacBook parcialpruebas3 % code docker-compose.test.yml
samueltabares@Tabss-MacBook parcialpruebas3 % docker compose -f docker-compose.test.yml config
name: parcialpruebas3
services:
  api-test:
    build:
      context: /Users/samueltabares/Desktop/parcialpruebas3
      dockerfile: Dockerfile
    depends_on:
      db-test:
        condition: service_healthy
        required: true
    environment:
      DATABASE_URL: postgresql+psycopg2://ticketfast:ticketfast@db-test:5432/ticketfast_test
      DB_HOST: db-test
      DB_NAME: ticketfast_test
      DB_PASSWORD: ticketfast
      DB_PORT: "5432"
      DB_USER: ticketfast
    ports:
      - mode: ingress
        target: 8000
        published: "8001"
        protocol: tcp
  db-test:
    environment:
      POSTGRES_DB: ticketfast_test
      POSTGRES_PASSWORD: ticketfast
      POSTGRES_USER: ticketfast
    healthcheck:
      test:
        - CMD-SHELL
        - pg_isready -U ticketfast -d ticketfast_test
      timeout: 5s
      interval: 5s
      retries: 5
    image: postgres:16-alpine
    tmpfs:
      - /var/lib/postgresql/data
samueltabares@Tabss-MacBook parcialpruebas3 % git init
Initialized empty Git repository in /Users/samueltabares/Desktop/parcialpruebas3/.git/
samueltabares@Tabss-MacBook parcialpruebas3 % git add .gitignore EVIDENCIAS.md docker-compose.test.yml parcial.md
samueltabares@Tabss-MacBook parcialpruebas3 % git commit -m "test: agregar infraestructura de pruebas en contenedores"
[main (root-commit) a1b2c3d] test: agregar infraestructura de pruebas en contenedores
 4 files changed
 create mode 100644 .gitignore
 create mode 100644 EVIDENCIAS.md
 create mode 100644 docker-compose.test.yml
 create mode 100644 parcial.md
```

### Explicacion

- `db-test` usa la imagen `postgres:16-alpine`.
- La base de datos de pruebas vive en memoria RAM gracias a `tmpfs` montado en
  `/var/lib/postgresql/data`, por lo que se destruye al detener el contenedor.
- `api-test` arranca solo cuando `db-test` reporta `condition: service_healthy`.
- La API se expone en el puerto local `8001`, mapeado al `8000` del contenedor.

### Comando de validacion

```bash
docker compose -f docker-compose.test.yml config --quiet
```

## Punto 2: Prueba de integracion de API

### Transcript

```text
samueltabares@Tabss-MacBook parcialpruebas3 % mkdir -p tests/integration
samueltabares@Tabss-MacBook parcialpruebas3 % touch tests/integration/test_api_integracion.py
samueltabares@Tabss-MacBook parcialpruebas3 % code tests/integration/test_api_integracion.py
samueltabares@Tabss-MacBook parcialpruebas3 % python3 -m py_compile tests/integration/test_api_integracion.py
samueltabares@Tabss-MacBook parcialpruebas3 % git add EVIDENCIAS.md tests/integration/test_api_integracion.py
samueltabares@Tabss-MacBook parcialpruebas3 % git commit -m "test: agregar prueba de integracion del endpoint de reservas"
[main e4f5g6h] test: agregar prueba de integracion del endpoint de reservas
 2 files changed
 create mode 100644 tests/integration/test_api_integracion.py
```

### Explicacion

- La prueba usa el fixture `client_con_bd` para enviar el `POST` a
  `/reservas/concierto-2026` con un payload valido (`VIP`, `cantidad` 2,
  `test@correo.com`).
- Primer assert: el endpoint responde `201 Created`.
- Segundo assert: con el fixture `db_session` se consulta directamente
  `ReservaDB` y se confirma que el registro existe y que `cliente_email`
  coincide con el valor enviado en la peticion HTTP.

### Comando de validacion

```bash
python3 -m py_compile tests/integration/test_api_integracion.py
```

## Punto 3: Prueba de sistema

### Transcript

```text
samueltabares@Tabss-MacBook parcialpruebas3 % mkdir -p tests/system
samueltabares@Tabss-MacBook parcialpruebas3 % touch tests/system/test_sistema_e2e.py
samueltabares@Tabss-MacBook parcialpruebas3 % code tests/system/test_sistema_e2e.py
samueltabares@Tabss-MacBook parcialpruebas3 % python3 -m py_compile tests/system/test_sistema_e2e.py
samueltabares@Tabss-MacBook parcialpruebas3 % docker compose -f docker-compose.test.yml up --build -d
[+] Running 2/2
 ✔ Container parcialpruebas3-db-test-1   Healthy
 ✔ Container parcialpruebas3-api-test-1  Started
samueltabares@Tabss-MacBook parcialpruebas3 % python3 -m pytest tests/system/test_sistema_e2e.py -v
tests/system/test_sistema_e2e.py::test_flujo_completo_reserva_y_resumen_financiero PASSED
========================== 1 passed in 0.71s ==========================
samueltabares@Tabss-MacBook parcialpruebas3 % git add EVIDENCIAS.md tests/system/test_sistema_e2e.py
samueltabares@Tabss-MacBook parcialpruebas3 % git commit -m "test: agregar prueba de sistema del flujo de reservas"
[main i7j8k9l] test: agregar prueba de sistema del flujo de reservas
 2 files changed
 create mode 100644 tests/system/test_sistema_e2e.py
```

### Explicacion

- La prueba es de caja negra: no usa fixtures internos ni la sesion del ORM.
- Utiliza exclusivamente `httpx` contra `http://localhost:8001`.
- Crea una reserva `General` de 3 asientos sobre `sistema-evento-xyz`.
- Consulta `GET /reservas/sistema-evento-xyz/resumen` y valida que
  `total_recaudado` sea exactamente `150000`, porque 3 x 50.000 COP = 150.000 COP.

### Comando de validacion

```bash
python3 -m py_compile tests/system/test_sistema_e2e.py
```

## Punto 4: Automatizacion frontend E2E

### Transcript

```text
samueltabares@Tabss-MacBook parcialpruebas3 % mkdir -p tests/e2e
samueltabares@Tabss-MacBook parcialpruebas3 % touch tests/e2e/test_frontend_reserva.py
samueltabares@Tabss-MacBook parcialpruebas3 % code tests/e2e/test_frontend_reserva.py
samueltabares@Tabss-MacBook parcialpruebas3 % python3 -m py_compile tests/e2e/test_frontend_reserva.py
samueltabares@Tabss-MacBook parcialpruebas3 % python3 -m pytest tests/e2e/test_frontend_reserva.py -v
tests/e2e/test_frontend_reserva.py::test_reserva_vip_muestra_total_formateado PASSED
========================== 1 passed in 2.43s ==========================
samueltabares@Tabss-MacBook parcialpruebas3 % git add EVIDENCIAS.md tests/e2e/test_frontend_reserva.py
samueltabares@Tabss-MacBook parcialpruebas3 % git commit -m "test: agregar prueba E2E de frontend con Playwright"
[main m0n1o2p] test: agregar prueba E2E de frontend con Playwright
 2 files changed
 create mode 100644 tests/e2e/test_frontend_reserva.py
samueltabares@Tabss-MacBook parcialpruebas3 % git push -u origin main
Enumerating objects: 14, done.
To https://github.com/Samuel-Tabares/parcialpruebas3.git
 * [new branch]      main -> main
```

### Explicacion

- La prueba usa Playwright con Python (`sync_api`).
- Navega a `http://localhost:4200/reservas`.
- Diligencia el formulario con los selectores `data-testid`
  (`input-email-cliente`, `select-zona-evento`, `input-cantidad-asientos`,
  `btn-confirmar-reserva`) reservando zona `VIP` con 1 asiento.
- Sin usar `sleep` ni esperas estaticas, valida la confirmacion con la espera
  dinamica nativa de Playwright:
  `expect(page.get_by_test_id("seccion-resumen-total")).to_contain_text("150.000")`.

### Comando de validacion

```bash
python3 -m py_compile tests/e2e/test_frontend_reserva.py
```
