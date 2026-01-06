documentacion de databricks con conexion por sap dentro de un entorno local con docker (simulacion jdbc / files)
Simula un entorno Databricks local utilizando Docker, Apache Spark y PostgreSQL, donde:
PostgreSQL actúa como simulador de SAP (base de datos operativa)

Los datos de SAP se simulan mediante archivos CSV en Landing

Spark procesa los datos en capas Bronze, Silver y Gold

Los procesos se ejecutan como jobs de Spark (spark-submit)

Gold se carga en PostgreSQL para consumo analítico

Se valida todo en entorno local antes de llevarlo a cloud (Databricks / AWS / Azure)

creacion del entorno docker

primero se crea el contenedor de docker con los parametros que vamos a usar para este proyecto

dentro de docker-compose.yml

vamos a crear los contenedores que vamos a necesitar:

Spark (master y worker)
PostgreSQL (simulador SAP / base analítica)
Jupyter (opcional para exploración)


luego lo desplegamos con:

docker-compose up -d
estructura del proyecto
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

conexion a postgresql (pgAdmin)

vamos al pgAdmin y nos conectamos a la base de datos que vamos a usar

con los siguientes parametros de conexion

Name: postgres_sap_sim

Tab Connection

Host name / address: localhost
Port: 5432
Maintenance database: sapdb
Username: sap_user
Password: sap_pass

PostgreSQL cumple dos funciones:

Simular SAP como fuente de datos
Almacenar las tablas finales Gold para consumo

verificacion de servicios levantados

si todo se levanto bien podemos verificar los servicios:

Spark Master UI:

http://localhost:8080/

Jupyter Lab:

http://localhost:8888/

si te pide token en la terminal escribi:

docker logs jupyter


y buscar una url parecida a esta:

http://127.0.0.1:8888/lab?token=XXXXXXXX

jdbc driver postgresql

descargamos el driver JDBC de PostgreSQL:

https://jdbc.postgresql.org/download/

guardar el .jar en:

jars/postgresql-42.7.3.jar


este driver es utilizado por Spark para escribir los datos Gold en PostgreSQL vía JDBC

capa landing (simulacion sap)

los datos de SAP se simulan mediante archivos CSV que se dejan en:

landing/sap/clientes/


ejemplo:

pacientesbronce.csv  
pacientesbronce_incremental.csv  


cada archivo representa una extracción de SAP en un momento distinto

job landing_to_bronze.py

este job:

lee los CSV desde Landing
define el schema explícito (estilo SAP)
agrega metadata de ingestion
guarda los datos en formato Parquet en Bronze
soporta incremental (append)


ejecucion:

docker exec -it spark /opt/spark/bin/spark-submit \
  /opt/spark/work-dir/jobs/landing_to_bronze.py

capa bronze

Bronze almacena los datos crudos normalizados:

formato Parquet
sin transformaciones de negocio
con metadata de ingestion
acumulativo (incremental)


ruta:

/opt/spark/work-dir/bronze/clientes_sap/

job bronze_to_silver.py

este job aplica reglas de calidad y negocio:

elimina registros con campos críticos nulos
elimina duplicados por id
conserva el último registro por id (simulación SAP delta)
deja datos listos para consumo analítico


ejecucion:

docker exec -it spark /opt/spark/bin/spark-submit \
  /opt/spark/work-dir/jobs/bronze_to_silver.py

capa silver

Silver representa datos curados:

sin nulos
sin duplicados
datos confiables
listos para agregaciones


ruta:

/opt/spark/work-dir/silver/clientes_sap/


verificacion manual (opcional):

docker exec -it spark /opt/spark/bin/spark-shell


dentro del spark-shell:

val df = spark.read.parquet("/opt/spark/work-dir/silver/clientes_sap")
df.show(false)
df.printSchema()

job silver_to_gold.py

este job genera las tablas analíticas Gold:

edad promedio de pacientes
cantidad de pacientes por obra social
cantidad de turnos por día


ejecucion:

docker exec -it spark /opt/spark/bin/spark-submit \
  /opt/spark/work-dir/jobs/silver_to_gold.py

capa gold

Gold contiene datos agregados listos para BI:

gold/
├── edad_promedio/
├── clientes_por_obra_social/
└── turnos_por_dia/

job gold_to_postgres.py

este job:

lee los Parquet Gold
escribe las tablas finales en PostgreSQL
crea automáticamente las columnas y tipos
sobrescribe los datos en cada ejecución


ejecucion:

docker exec -it spark /opt/spark/bin/spark-submit \
  --jars /opt/spark/work-dir/jars/postgresql-42.7.3.jar \
  /opt/spark/work-dir/jobs/gold_to_postgres.py

consulta de datos gold en postgresql

desde pgAdmin podemos consultar:

SELECT * FROM gold.edad_promedio;
SELECT * FROM gold.clientes_por_obra_social;
SELECT * FROM gold.turnos_por_dia;


estas tablas representan el output final del pipeline, listo para:

Power BI
Tableau
Databricks SQL
Athena / Redshift / BigQuery (en cloud)

conclusion

este proyecto replica un flujo real de Databricks:

ingestión incremental
arquitectura por capas (Landing / Bronze / Silver / Gold)
procesamiento distribuido con Spark
persistencia analítica en base relacional
validación completa en entorno local


permitiendo desarrollar y probar pipelines de datos antes de migrar a cloud.