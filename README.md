# Auka Vocacional

Auka Vocacional es una aplicación web interactiva que ayuda a los jóvenes de secundaria a descubrir su vocación profesional mediante un test divertido y amigable. El sistema utiliza la API de OpenAI para generar preguntas personalizadas y sugerencias de áreas de estudio basadas en las respuestas del usuario. Los datos recolectados se guardan automáticamente en una hoja de cálculo de Google Sheets para su posterior análisis.

---

## Características Principales

- **Test Vocacional Interactivo**: 10 preguntas de opción múltiple generadas por OpenAI.
- **Resultados Personalizados**: Sugerencias de áreas de conocimiento como ciencias, artes, tecnología, comunicación, y más.
- **Integración con Google Sheets**: Los datos se guardan automáticamente en una hoja de cálculo.
- **Diseño Responsive**: Interfaz amigable y adaptable a diferentes dispositivos, incluyendo móviles.
- **Validación de Datos**: Control para asegurar que los campos como teléfono solo acepten números.
- **Seguridad**: Uso de variables de entorno para proteger claves API y credenciales.

---

## Tecnologías Utilizadas

- **Frontend**: HTML, CSS, JavaScript.
- **Backend**: Python, Flask.
- **APIs**: OpenAI API, Google Sheets API.
- **Herramientas**: Google Cloud, GitHub.

---

## Instalación

Sigue estos pasos para configurar y ejecutar el proyecto en tu entorno local:

1. **Clona el Repositorio**:
   ```bash
   git clone https://github.com/tomisilveira/auka_vocacional_simple
   cd auka-vocacional
   ```

2. **Instala las Dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configura las Variables de Entorno**:
   Crea un archivo `.env` en la raíz del proyecto y agrega las siguientes variables:
   ```plaintext
   SECRET_KEY=tu_clave_secreta
   OPENAI_API_KEY=tu_api_key_de_openai
   GOOGLE_CREDENTIALS_PATH=./credentials.json
   GOOGLE_SHEET_ID=tu_id_de_google_sheet
   ```

4. **Configura Google Sheets**:
   - Crea una hoja de cálculo en Google Sheets y compártela con el correo electrónico de la cuenta de servicio (`client_email` en el JSON de credenciales).
   - Nombra las columnas: `Nombre`, `Teléfono contacto`, `Correo Electrónico`, `Localidad`, `Edad`, `Preguntas`, `Respuestas`, `Resultados`.

5. **Ejecuta la Aplicación**:
   ```bash
   python app.py
   ```

6. **Accede a la Aplicación**:
   Abre tu navegador y visita [http://127.0.0.1:5000](http://127.0.0.1:5000).

---

## Estructura del Proyecto

```
auka-vocacional/
│
├── app.py                  # Archivo principal de la aplicación
├── requirements.txt        # Dependencias del proyecto
├── .env                    # Variables de entorno (clave secreta, API Key, credenciales de Google)
├── .gitignore              # Archivo para ignorar archivos sensibles
├── README.md               # Documentación del proyecto
├── static/                 # Carpeta para archivos estáticos (CSS, JS, imágenes)
│   └── styles.css          # Estilos CSS
├── templates/              # Carpeta para plantillas HTML
│   ├── index.html          # Página de inicio
│   ├── test.html           # Página del test
│   └── results.html        # Página de resultados
└── scripts.js              # Archivo JavaScript para transiciones
```

---

## Contribuciones

¡Las contribuciones son bienvenidas! Si deseas mejorar el proyecto, sigue estos pasos:

1. Haz un fork del repositorio.
2. Crea una rama para tu feature o corrección:
   ```bash
   git checkout -b nombre-de-tu-feature
   ```
3. Realiza tus cambios y haz commit:
   ```bash
   git commit -m "Agrega nueva funcionalidad"
   ```
4. Envía un pull request.

---

## Licencia

Este proyecto está bajo la licencia MIT. Consulta el archivo LICENSE para más detalles.

---

## Contacto

Si tienes alguna pregunta o sugerencia, no dudes en contactarme:

- **Nombre**: Tomás Santiago Silveira
- **Email**: [tsilveira@neuquen.gov.ar](mailto:tsilveira@neuquen.gov.ar)
- **GitHub**: [tu-usuario](https://github.com/tomisilveira)

¡Gracias por usar Auka Vocacional! Esperamos que te sea útil para descubrir tu vocación profesional. 🚀