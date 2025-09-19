from flask import Flask, render_template, request, redirect, url_for, session
import openai
import os
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from dotenv import load_dotenv
import json
import re

# Cargar variables de entorno desde .env
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "mi_clave_secreta_por_defecto")

# Configurar la API de OpenAI
openai.api_key = os.getenv("OPENAI_API_KEY")

# Configura la API de Google Sheets
def setup_google_sheets():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    
    google_creds_path = os.getenv('GOOGLE_CREDENTIALS_PATH')
    if not google_creds_path or not os.path.exists(google_creds_path):
        raise ValueError("El archivo de credenciales de Google no está configurado o no existe.")
    
    creds = ServiceAccountCredentials.from_json_keyfile_name(google_creds_path, scope)
    client = gspread.authorize(creds)
    spreadsheet = client.open_by_key(os.getenv("GOOGLE_SHEET_ID"))
    worksheet = spreadsheet.sheet1  # Selecciona la primera hoja de trabajo
    return worksheet

# Guardar datos en Google Sheets
def save_to_google_sheets(data):
    try:
        worksheet = setup_google_sheets()
        worksheet.append_row([
            data['name'],
            data['phone'],
            data['email'],
            data['location'],
            data['age'],
            '\n'.join(data['questions']),
            '\n'.join(data['responses']),
            data['results']
        ])
        return True
    except Exception as e:
        print(f"Error al guardar en Google Sheets: {e}")
        return False

@app.route('/')
def index():
    session.clear()
    return render_template('index.html')

@app.route('/start_test', methods=['POST'])
def start_test():
    session['user_data'] = {
        'name': request.form.get('name', ''),
        'phone': request.form.get('phone', ''),
        'email': request.form.get('email', ''),
        'location': request.form.get('location', ''),
        'age': request.form.get('age', '')
    }
    session['questions'] = []
    session['responses'] = []
    session['current_question'] = 0

    # Prompt mejorado para áreas de conocimiento
    prompt = """
    Genera EXACTAMENTE 10 preguntas divertidas y creativas para jóvenes de secundaria que buscan orientación vocacional.
    FORMATO OBLIGATORIO para cada pregunta (usa una línea en blanco entre preguntas):

    1. ¿[Pregunta sobre áreas de conocimiento o intereses]?
    a) [Opción divertida y concreta relacionada con ciencias]
    b) [Opción divertida y concreta relacionada con artes]
    c) [Opción divertida y concreta relacionada con tecnología]

    Las preguntas deben cubrir:
    - Ciencias naturales
    - Artes visuales y escénicas
    - Tecnología y programación
    - Comunicación y medios
    - Negocios y emprendimiento
    - Deportes y actividades físicas
    - Innovación y creatividad
    - Trabajo en equipo
    - Resolución de problemas
    - Valores personales

    Genera las 10 preguntas ahora:
    """

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un orientador vocacional experto. Genera preguntas siguiendo EXACTAMENTE el formato solicitado."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.8
        )
        raw_text = response['choices'][0]['message']['content'].strip()

        # Procesar preguntas
        questions = []
        lines = raw_text.split('\n')
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if re.match(r'^\d+\.', line):
                question_parts = [line]
                j = i + 1
                options_found = 0
                while j < len(lines) and options_found < 3:
                    option_line = lines[j].strip()
                    if re.match(r'^[abc]\)', option_line):
                        question_parts.append(option_line)
                        options_found += 1
                    j += 1
                if len(question_parts) == 4:
                    questions.append('\n'.join(question_parts))
                i = j
            else:
                i += 1

        session['questions'] = questions[:10]
        session['current_question'] = 0
        session.modified = True

    except Exception as e:
        print(f"Error al generar preguntas: {e}")
        session['questions'] = []
        session['current_question'] = 0
        session.modified = True

    return redirect(url_for('test'))

@app.route('/test', methods=['GET', 'POST'])
def test():
    # Verificación de sesión
    if 'questions' not in session or 'current_question' not in session:
        print("Sesión incompleta, redirigiendo al inicio")
        return redirect(url_for('index'))
    
    if 'responses' not in session:
        session['responses'] = []
    
    print(f"\n=== Test: Pregunta {session.get('current_question', 0) + 1} de {len(session.get('questions', []))} ===")
    
    if request.method == 'POST':
        response = request.form.get('response')
        if response:
            # Guardar la respuesta
            session['responses'].append(response)
            session.modified = True
            
            print(f"Respuesta guardada: {response}")
            print(f"Total de respuestas: {len(session['responses'])}")
            
            # Verificar si hemos completado todas las preguntas
            if len(session['responses']) >= len(session['questions']):
                print("Todas las preguntas respondidas, generando resultados...")
                return redirect(url_for('results'))
            
            # Avanzar a la siguiente pregunta
            session['current_question'] += 1
            session.modified = True
            
            return redirect(url_for('test'))
    
    # GET request - mostrar pregunta actual
    current_q_index = session.get('current_question', 0)
    questions = session.get('questions', [])
    
    # Verificar que el índice sea válido
    if current_q_index >= len(questions):
        print("Índice de pregunta fuera de rango, redirigiendo a resultados")
        return redirect(url_for('results'))
    
    try:
        current_question = questions[current_q_index]
        question_lines = [line.strip() for line in current_question.split('\n') if line.strip()]
        
        if len(question_lines) >= 4:
            question = question_lines[0]
            option_a = question_lines[1]
            option_b = question_lines[2]
            option_c = question_lines[3]
        else:
            # Pregunta de respaldo si el formato está mal
            question = f"Pregunta {current_q_index + 1}: ¿Cuál opción prefieres?"
            option_a = "a) Opción A"
            option_b = "b) Opción B"
            option_c = "c) Opción C"
        
        return render_template('test.html', 
                             question=question, 
                             option_a=option_a, 
                             option_b=option_b, 
                             option_c=option_c,
                             current=current_q_index + 1,
                             total=len(questions))
    
    except Exception as e:
        print(f"Error al procesar pregunta: {e}")
        return "Error al procesar la pregunta", 500

@app.route('/results')
def results():
    # Verificar que tengamos los datos necesarios
    if 'responses' not in session or 'questions' not in session or 'user_data' not in session:
        print("Faltan datos en la sesión")
        return redirect(url_for('index'))
    
    responses = session.get('responses', [])
    questions = session.get('questions', [])
    
    print(f"\n=== Generando resultados ===")
    print(f"Respuestas: {len(responses)}")
    print(f"Preguntas: {len(questions)}")
    
    # Verificar que se hayan respondido todas las preguntas
    if len(responses) < len(questions):
        print(f"Faltan respuestas: {len(responses)} de {len(questions)}")
        return redirect(url_for('test'))
    
    # Crear un resumen de las respuestas para el análisis
    response_summary = []
    for i, (q, r) in enumerate(zip(questions, responses)):
        response_summary.append(f"Pregunta {i+1}: {r}")
    
    # Prompt conciso para generar solo 3 áreas de estudio
    prompt = f"""
    Analiza estas respuestas del test vocacional: {', '.join(response_summary)}
    
    Dame EXACTAMENTE 3 áreas de estudio recomendadas con este formato:
    
    1. [Área de estudio]: [Una oración explicando por qué es adecuada]
    2. [Área de estudio]: [Una oración explicando por qué es adecuada]
    3. [Área de estudio]: [Una oración explicando por qué es adecuada]
    
    Sé CONCISO. Máximo 2 líneas por área.
    """
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un orientador vocacional. Da respuestas CONCISAS y DIRECTAS. Máximo 2 líneas por recomendación."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.7
        )
        results_text = response['choices'][0]['message']['content']
        print("Resultados generados exitosamente")
        
    except Exception as e:
        print(f"Error al generar resultados con OpenAI: {e}")
        # Resultado de respaldo conciso
        results_text = """
        **Áreas de estudio recomendadas:**
        
        1. **Ingeniería en Sistemas**: Tu perfil muestra aptitud para resolver problemas lógicos y trabajar con tecnología.
        
        2. **Administración de Empresas**: Demuestras habilidades de liderazgo y visión estratégica para los negocios.
        
        3. **Psicología**: Tu interés en trabajar con personas y entender comportamientos humanos es notable.
        """
    
    # Guardar en Google Sheets
    user_data = session.get('user_data', {})
    try:
        data_to_save = {
            'name': user_data.get('name', 'Sin nombre'),
            'phone': user_data.get('phone', 'Sin teléfono'),
            'email': user_data.get('email', 'Sin email'),
            'location': user_data.get('location', 'Sin ubicación'),
            'age': user_data.get('age', 'Sin edad'),
            'questions': questions,
            'responses': responses,
            'results': results_text
        }
        save_to_google_sheets(data_to_save)
        print("Datos guardados en Google Sheets")
    except Exception as e:
        print(f"Error al guardar en Google Sheets: {e}")
        # Continuar aunque falle el guardado
    
    return render_template('results.html', 
                         results=results_text, 
                         user_data=user_data,
                         total_questions=len(questions))

if __name__ == '__main__':
    app.run(debug=True)