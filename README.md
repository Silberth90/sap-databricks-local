# Documentación de Databricks-like con conexión SAP (JDBC) en entorno local con Docker
Objetivo del proyecto

## Simular un entorno Databricks-like en local utilizando Docker, Apache Spark y PostgreSQL, donde:

PostgreSQL actúa como simulador de SAP accesible vía JDBC

Spark consume datos vía JDBC y CSV

Los procesos se ejecutan como jobs batch

Se implementa una arquitectura por capas:

    Landing

    Bronze

    Silver

    Gold

Todo el flujo se valida en entorno local antes de migrar a cloud

Este proyecto replica un flujo típico de SAP → Databricks / Lakehouse.

## Arquitectura general
SAP simulado (PostgreSQL / CSV)
            |
            v
          Landing
            |
            v
          Bronze (Parquet)
            |
            v
          Silver (Parquet – calidad)
            |
            v
          Gold (Agregados)
            |
            v
      PostgreSQL (consumo)

## Creación del entorno Docker

Primero se crea el entorno Docker con los servicios necesarios para el proyecto.

Servicios utilizados:

Apache Spark (Master + Worker)

PostgreSQL (simulador SAP)

Jupyter Notebook (opcional, exploración)

PgAdmin (visualización de datos)

## Levantar el entorno
    docker-compose up -d

## estructura del proyecto
spark_postgres/

    ├── docker-compose.yml
    
    ├── landing/
    
    │   └── sap/
    
    │       └── clientes/
    
    │           ├── pacientesbronce.csv
    
    │           └── pacientesbronce_incremental.csv
    
    ├── bronze/
    
    │   └── clientes_sap/
    
    ├── silver/
    
    │   └── clientes_sap/
    
    ├── gold/
    
    │   ├── edad_promedio/
    
    │   ├── clientes_por_obra_social/
    
    │   └── turnos_por_dia/
    
    ├── jobs/
    
    │   ├── landing_to_bronze.py
    
    │   ├── bronze_to_silver.py
    
    │   ├── silver_to_gold.py
    
    │   └── gold_to_postgres.py
    
    ├── jars/
    
    │   └── postgresql-42.7.3.jar
    
    ├── notebooks/
    
    └── README.md

## Conexión a PostgreSQL (SAP simulado)

Se utiliza PgAdmin para conectarse a la base que simula SAP.

Parámetros de conexión

Name: postgres_sap_sim

Tab Connection

Host name / address: localhost

Port: 5432

Maintenance database: sapdb

Username: sap_user

Password: sap_pass

Verificación de servicios

Una vez levantado Docker, verificar:

## Spark UI
    http://localhost:8080

## Jupyter Notebook
    http://localhost:8888

Si Jupyter solicita token:

docker logs jupyter


Buscar una URL similar a:

http://127.0.0.1:8888/lab?token=XXXX

JDBC Driver PostgreSQL

Spark necesita el driver JDBC para conectarse a PostgreSQL.

## Descarga oficial:

https://jdbc.postgresql.org/download/

Ubicar el .jar en:

jars/postgresql-42.7.3.jar

Ejecución de los Jobs
Landing → Bronze

## Lee archivos CSV desde Landing y los guarda en Parquet en Bronze.

docker exec -it spark /opt/spark/bin/spark-submit /opt/spark/work-dir/jobs/landing_to_bronze.py


Características:

Lectura con schema explícito (SAP-like)

Modo append (incremental)

Se agregan metadatos:

ingestion_ts

source_file

Bronze → Silver

## Aplica reglas de calidad y depuración.

docker exec -it spark /opt/spark/bin/spark-submit /opt/spark/work-dir/jobs/bronze_to_silver.py


Reglas Silver:

Eliminación de nulos

Eliminación de duplicados

Conserva el último registro por id

Esto simula una capa Silver real tipo Databricks.

Verificación de Silver
docker exec -it spark /opt/spark/bin/spark-shell


## Dentro del shell:

val df = spark.read.parquet("/opt/spark/work-dir/silver/clientes_sap")
df.show(false)
df.printSchema()


Resultados:

Datos limpios

Sin duplicados

Esquema consistente

Silver → Gold

Se generan métricas de negocio listas para consumo:

Edad promedio

Pacientes por obra social

Turnos por día

Estas métricas se almacenan en Parquet en la capa Gold.

Carga de Gold en PostgreSQL

## Carga las tablas Gold en PostgreSQL para consumo analítico.

docker exec -it spark /opt/spark/bin/spark-submit \
--jars /opt/spark/work-dir/jars/postgresql-42.7.3.jar \
/opt/spark/work-dir/jobs/gold_to_postgres.py


## Las tablas quedan disponibles en el esquema gold dentro de sapdb.

Estrategia de carga incremental

    Cada nuevo CSV en Landing representa una extracción diaria de SAP

    Bronze utiliza append

    Silver deduplica por clave de negocio (id)

    Gold se recalcula desde Silver

Esto replica un flujo incremental real de SAP / Databricks.

# Resultado final

    Entorno local tipo Databricks

    Procesamiento distribuido con Spark

    Persistencia en Parquet

    Capas bien definidas

    Carga final en base relacional

    Proyecto reproducible y escalable


