from pyspark.sql import SparkSession
from pyspark.sql.functions import input_file_name, current_timestamp
from pyspark.sql.types import (
    StructType, StructField,
    IntegerType, StringType, TimestampType
)

spark = SparkSession.builder.appName("landing_to_bronze").getOrCreate()

# Paths
landing_path = "/opt/spark/work-dir/landing/sap/clientes/*.csv"
bronze_path  = "/opt/spark/work-dir/bronze/clientes_sap/parquet"

# Schema explícito (SAP-like)
schema = StructType([
    StructField("id", IntegerType(), True),
    StructField("nombre", StringType(), True),
    StructField("edad", IntegerType(), True),
    StructField("obra_social", StringType(), True),
    StructField("fecha_turno", TimestampType(), True),
])

# Leer CSV desde Landing
df = (
    spark.read
    .option("header", True)
    .schema(schema)
    .csv(landing_path)
    .withColumn("ingestion_ts", current_timestamp())
    .withColumn("source_file", input_file_name())
)

# Guardar en Bronze (append = incremental)
df.write.mode("append").parquet(bronze_path)

spark.stop()
