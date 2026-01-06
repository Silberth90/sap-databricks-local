from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("gold_to_postgres") \
    .getOrCreate()

jdbc_url = "jdbc:postgresql://postgres:5432/sapdb"
jdbc_props = {
    "user": "sap_user",
    "password": "sap_pass",
    "driver": "org.postgresql.Driver",
    "batchsize": "1000",
    "truncate": "true"
}

# ===== EDAD PROMEDIO =====
df_edad = spark.read.parquet("/opt/spark/work-dir/gold/edad_promedio")
df_edad.show()

df_edad.write \
    .mode("overwrite") \
    .jdbc(jdbc_url, "gold.edad_promedio", properties=jdbc_props)

# ===== PACIENTES POR OBRA SOCIAL =====
df_os = spark.read.parquet("/opt/spark/work-dir/gold/pacientes_por_obra_social")
df_os.show()

df_os.write \
    .mode("overwrite") \
    .jdbc(jdbc_url, "gold.pacientes_por_obra_social", properties=jdbc_props)

# ===== TURNOS POR DIA =====
df_turnos = spark.read.parquet("/opt/spark/work-dir/gold/turnos_por_dia")
df_turnos.show()

df_turnos.write \
    .mode("overwrite") \
    .jdbc(jdbc_url, "gold.turnos_por_dia", properties=jdbc_props)

spark.stop()
