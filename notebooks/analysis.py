import pandas as pd
import matplotlib.pyplot as plt

# Pasamos los meses en español a números
mapa_meses = {
    'ene': '01', 'feb': '02', 'mar': '03', 'abr': '04', 'may': '05', 'jun': '06',
    'jul': '07', 'ago': '08', 'sep': '09', 'oct': '10', 'nov': '11', 'dic': '12'
}
# Creamos una funcion para el estandarizado de la fecha a formato ISO
def estandarizar_fecha(texto): # Creamos una funcion para estandarizar la fecha ya que el formato es "mes-año" en español
    if not isinstance(texto, str): return texto # Si no es string, retornamos el mismo valor (posiblemente NaN)
    try: # Camino correcto
        texto = texto.lower().strip() # Pasamos a minusculas y quitamos espacios
        parts = texto.split('-')  # Separamos por guion
        if len(parts) != 2: return None # Verificamos si tenemos dos partes realmente y sino retornamos None
        
        mes_str, anio_str = parts # Asignamos las partes a variables
        mes_num = mapa_meses.get(mes_str) # Obtenemos el numero del mes del mapa
         # Si el mes es valido, procedemos a construir la fecha en formato ISO
        
        if mes_num:
            anio_num = int(anio_str)
            if anio_num > 50:
                siglo = "19"
            else:
                siglo = "20"
                
            return f"{siglo}{anio_str}-{mes_num}-01"
            
    except Exception as e:
        return None
    return None

# Cargamos los datos, pero utilizamos el separador correcto
df = pd.read_csv("../data/IPC - 03-11-2023.csv", sep=";")
# Limpiamos los nombres de las columnas
df.columns = df.columns.str.strip()
# Agarramos la fecha en ISO y utilizamos la función creada
df['date_iso'] = df['Periodo'].apply(estandarizar_fecha)
# Convertimos a datetime
df['date'] = pd.to_datetime(df['date_iso'])

# 4. Procesar la inflación (Columna 'Nacional') y convertir a numérico 
df['inflation'] = pd.to_numeric(df['Nacional'], errors='coerce')

# Eliminamos filas que no tengan fecha o dato de inflación válido
df = df.dropna(subset=['date', 'inflation'])

# Ordenamos cronológicamente
df = df.sort_values(by='date')

# --- TU ANÁLISIS ---

# Análisis básico
print(df.describe())

# Gráfico 1: Evolución temporal
plt.figure(figsize=(12, 6))
plt.plot(df['date'], df['inflation'])
plt.title('Evolución de la Inflación Mensual (Nacional)')
plt.xlabel('Fecha')
plt.ylabel('Tasa de Inflación')
plt.grid(True)
plt.savefig('evolucion_ipc.png') # Guardar imagen
plt.show()

# Cálculo de variación anual (Promedio mensual del año)
df['year'] = df['date'].dt.year
annual_inflation = df.groupby('year')['inflation'].mean().reset_index()

# Gráfico 2: Variación Anual
plt.figure(figsize=(12, 6))
plt.bar(annual_inflation['year'], annual_inflation['inflation'])
plt.title('Promedio Mensual de Inflación por Año')
plt.xlabel('Año')
plt.ylabel('Inflación Promedio Mensual')
plt.grid(axis='y')
plt.savefig('variacion_anual.png') # Guardar imagen
plt.show()

# Guardar CSV resultante
annual_inflation.to_csv("annual_inflation_argentina.csv", index=False)