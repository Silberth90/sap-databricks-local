from pyspark.sql import SparkSession
from pyspark.sql.functions import count

spark = SparkSession.builder.appName("silver_to_gold_obra_social").getOrCreate()

SILVER_PATH = "/opt/spark/work-dir/silver/clientes_sap/parquet"
GOLD_PATH = "/opt/spark/work-dir/gold/pacientes_por_obra_social"

df = spark.read.parquet(SILVER_PATH)

df_gold = df.groupBy("obra_social").agg(
    count("*").alias("cantidad_pacientes")
)

df_gold.show()

df_gold.write.mode("overwrite").parquet(GOLD_PATH)

spark.stop()
