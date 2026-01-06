from pyspark.sql import SparkSession
from pyspark.sql.window import Window
from pyspark.sql.functions import col, row_number

spark = SparkSession.builder \
    .appName("bronze_to_silver") \
    .getOrCreate()

BRONZE_PATH = "/opt/spark/work-dir/bronze/clientes_sap/parquet"
SILVER_PATH = "/opt/spark/work-dir/silver/clientes_sap"

df = spark.read.parquet(BRONZE_PATH)

# Reglas de calidad básicas
df_clean = (
    df
    .filter(col("id").isNotNull())
    .filter(col("edad").isNotNull())
)

# Regla SAP-like: quedarse con el registro más nuevo por ID
window_spec = (
    Window
    .partitionBy("id")
    .orderBy(col("ingestion_ts").desc())
)

df_silver = (
    df_clean
    .withColumn("rn", row_number().over(window_spec))
    .filter(col("rn") == 1)
    .drop("rn")
)

# Guardar Silver (estado actual)
df_silver.write \
    .mode("overwrite") \
    .parquet(SILVER_PATH)

spark.stop()
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = SparkSession.builder \
    .appName("bronze_to_silver") \
    .getOrCreate()

BRONZE_PATH = "/opt/spark/work-dir/bronze/clientes_sap/parquet"
SILVER_PATH = "/opt/spark/work-dir/silver/clientes_sap/parquet"

df = spark.read.parquet(BRONZE_PATH)

# Reglas Silver
df_silver = (
    df
    .filter(col("id").isNotNull())
    .filter(col("edad").isNotNull())
    .dropDuplicates(["id"])  # 👈 clave natural
)

df_silver.write.mode("overwrite").parquet(SILVER_PATH)

spark.stop()
