from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("jdbc_to_bronze_clientes")
    .getOrCreate()
)

jdbc_url = "jdbc:postgresql://postgres:5432/sapdb"

properties = {
    "user": "sap_user",
    "password": "sap_pass",
    "driver": "org.postgresql.Driver"
}

# Leer desde PostgreSQL
df_clientes = spark.read.jdbc(
    url=jdbc_url,
    table="clientes_sap",
    properties=properties
)

print("=== CLIENTES ===")
df_clientes.show()

# Guardar en Bronze (Parquet)
output_path = "/opt/spark/work-dir/bronze/clientes_sap"

df_clientes.write.mode("overwrite").parquet(output_path)

print(f"Datos guardados en {output_path}")

spark.stop()
