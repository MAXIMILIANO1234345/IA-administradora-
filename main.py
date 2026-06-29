import os
import time
from flask import Flask, request, jsonify
import google.generativeai as genai
from supabase import create_client, Client

app = Flask(__name__)

# Configuración de clientes
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

genai.configure(api_key=GEMINI_API_KEY)
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Configuración del agente con contexto de Base de Datos de Usuarios
instruccion_sistema = """
Eres un DBA gestionando una tabla de usuarios.
Traduce la intención a SQL estándar (PostgreSQL). 
Responde solo con el código SQL puro.
"""
modelo = genai.GenerativeModel('gemini-1.5-flash', system_instruction=instruccion_sistema)

@app.route('/ejecutar-agente', methods=['POST'])
def ejecutar_agente():
    inicio = time.time()
    datos = request.json
    instruccion = datos.get("instruccion", "")

    try:
        respuesta_ia = modelo.generate_content(instruccion)
        consulta_sql = respuesta_ia.text.strip().replace('```sql', '').replace('```', '')
        
        # Ejecución
        resultado_db = supabase.rpc("ejecutar_sql_crudo", {"query": consulta_sql}).execute()
        
        duracion = time.time() - inicio
        
        return jsonify({
            "status": "success",
            "sql": consulta_sql,
            "latencia_ms": round(duracion * 1000, 2)
        })
    except Exception as e:
        return jsonify({"status": "error", "detalle": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
