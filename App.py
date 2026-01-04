import streamlit as st
import time
import random
import requests

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(
    page_title="Tu Regalo Sorpresa",
    page_icon="🎁",
    layout="centered"
)

# --- ESTILOS CSS ---
st.markdown("""
    <style>
    /* FONDO Y TEXTO GENERAL */
    .stApp {
        background-color: #f0f2f6;
    }
    
    /* PANEL DE LETRAS */
    .board-container {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 5px;
        margin-bottom: 20px;
        background-color: #37474F;
        padding: 15px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .letter-box {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 35px;
        height: 45px;
        background-color: #ffffff;
        color: #000000;
        font-size: 20px;
        font-weight: bold;
        border-radius: 5px;
        border: 2px solid #333;
    }
    .letter-hidden { background-color: #cfd8dc; color: transparent; }
    .space-box { width: 15px; }

    /* PREGUNTA Y RELOJ */
    .question-box {
        font-size: 22px;
        font-weight: bold;
        text-align: center;
        margin-top: 10px;
        margin-bottom: 20px;
        color: #0D47A1;
        background-color: #E3F2FD;
        padding: 25px;
        border-radius: 15px;
        border: 2px solid #2196F3;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    /* ZONA DE RESOLVER (DESTACADA) */
    .solve-zone {
        background-color: #FFF3E0;
        border: 2px dashed #FF9800;
        padding: 15px;
        border-radius: 10px;
        margin-top: 30px;
        text-align: center;
    }

    /* BOTONES */
    div.stButton > button {
        width: 100%;
        height: 70px !important;
        font-size: 18px !important;
        font-weight: 600;
        border-radius: 12px;
        border: 1px solid #ddd;
        transition: all 0.2s;
        box-shadow: 0 2px 0 rgba(0,0,0,0.05);
    }
    div.stButton > button:active { transform: scale(0.98); }
    div.stButton > button:hover { border-color: #2196F3; color: #2196F3; }

    /* TARJETA FINAL */
    .winner-card {
        background-color: #e8f5e9;
        border: 3px solid #4CAF50;
        border-radius: 20px;
        padding: 20px;
        text-align: center;
        margin-top: 10px;
        animation: fadeIn 1s;
    }
    .winner-phrase { color: #1b5e20; font-size: 28px; font-weight: 900; margin: 15px 0; text-transform: uppercase; letter-spacing: 2px; }
    </style>
""", unsafe_allow_html=True)

# --- JAVASCRIPT PARA EL CRONÓMETRO VISUAL ---
# CAMBIO: AHORA INICIA EN 60 SEGUNDOS
def show_timer():
    timer_html = """
        <div id="timer_div" style="font-size:24px; font-weight:bold; color:#d32f2f; text-align:center; margin-bottom:10px;">
            ⏱️ Tiempo: <span id="time_left">60</span>s
        </div>
        <script>
            var timeleft = 60;
            var downloadTimer = setInterval(function(){
            if(timeleft <= 0){
                clearInterval(downloadTimer);
                document.getElementById("time_left").innerHTML = "0";
                document.getElementById("timer_div").style.color = "darkred";
                document.getElementById("timer_div").innerHTML = "⌛ ¡TIEMPO AGOTADO!";
            } else {
                document.getElementById("time_left").innerHTML = timeleft;
            }
            timeleft -= 1;
            }, 1000);
        </script>
    """
    st.components.v1.html(timer_html, height=50)

# --- DATOS DEL JUEGO ---
SECRET_PHRASE = "SALTO EN PARACAIDAS"
IMAGE_URL = "https://images.unsplash.com/photo-1529524987368-886d68a927a4?q=80&w=1000&auto=format&fit=crop"

# --- PREGUNTAS ---
questions = [
    {
        "q": "1. ¿Qué es lo que más miedo me da?",
        "options": ["Las arañas", "Las alturas", "El océano profundo", "Comer algo caducado"],
        "answer": "Las alturas",
        "error": "❌ ¡Falso! Eso me da un poco de asco/miedo, pero no es lo peor."
    },
    {
        "q": "2. La frase que más me has escuchado decir este año es:",
        "options": ["“Me voy a duchar”", "“Me haces un café”", "“Tengo hambreee”", "“Despiértate ya”"],
        "answer": "“Tengo hambreee”",
        "error": "❌ Incorrecto. Aunque lo otro también lo digo..."
    },
    {
        "q": "3. ¿Cuál ha sido el hobby que más me ha durado este año?",
        "options": ["Dibujar", "Pintar mandalas", "Crochet", "Leer"],
        "answer": "Leer",
        "error": "❌ ¡Ojalá! Pero me cansé rápido."
    },
    {
        "q": "4. De los deportes que he hecho, ¿cuál es mi favorito?",
        "options": ["Pádel", "Natación", "Rugby", "Equitación"],
        "answer": "Equitación",
        "error": "❌ Incorrecto. Ese deporte me gusta menos."
    },
    {
        "q": "5. Si vemos una serie juntos...",
        "options": ["La vemos bien, concentrados", "A los 10 mins estamos con el móvil", "Uno se duerme y el otro 'solo avanza un poquito'"],
        "answer": "Uno se duerme y el otro 'solo avanza un poquito'",
        "error": "❌ ¡Qué va! Ya sabes que eso casi nunca pasa."
    },
    {
        "q": "6. Cuando digo “no tengo hambre”, en realidad significa…",
        "options": ["No comeré nada", "Comeré solo una patata", "Comeré la mitad de lo tuyo", "Pediremos postre"],
        "answer": "Pediremos postre",
        "error": "❌ ¡Mentira! Siempre hay hueco."
    },
    {
        "q": "7. Si tuviéramos un perro tendríamos:",
        "options": ["Una trufilla salvaje 2.0", "Un Loki glotón 2.0", "Un Akita Inu", "Todos 🫣"],
        "answer": "Todos 🫣",
        "error": "❌ Te quedas corto/a... ¡Los quiero todos!"
    }
]

# --- ESTADO (SESSION STATE) ---
if 'current_q_index' not in st.session_state:
    st.session_state.current_q_index = 0
if 'revealed_indices' not in st.session_state:
    st.session_state.revealed_indices = set()
if 'phase' not in st.session_state:
    st.session_state.phase = 'question'
if 'game_won' not in st.session_state:
    st.session_state.game_won = False

# --- LÓGICA DE REVELADO ---
total_letters_count = len([c for c in SECRET_PHRASE if c != " "])
letters_per_turn = max(1, (total_letters_count // len(questions)) + 1)

def reveal_random_letters():
    hidden_indices = [i for i, char in enumerate(SECRET_PHRASE) 
                      if char != " " and i not in st.session_state.revealed_indices]
    if hidden_indices:
        to_reveal = random.sample(hidden_indices, min(len(hidden_indices), letters_per_turn))
        st.session_state.revealed_indices.update(to_reveal)

def draw_board():
    html = '<div class="board-container">'
    for i, char in enumerate(SECRET_PHRASE):
        if char == " ":
            html += '<div class="space-box"></div>'
        elif i in st.session_state.revealed_indices or st.session_state.game_won:
            bg = "#66BB6A" if st.session_state.game_won else "#ffffff"
            color = "#fff" if st.session_state.game_won else "#000"
            html += f'<div class="letter-box" style="background-color: {bg}; color: {color};">{char}</div>'
        else:
            html += '<div class="letter-box letter-hidden">_</div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

# --- PANTALLA DE VICTORIA ---
if st.session_state.game_won:
    st.balloons()
    time.sleep(1)
    st.markdown(f"""
        <div class="winner-card">
            <div style="font-size: 30px;">🎉 ¡¡ACERTASTE!! 🎉</div>
            <p style="font-size: 18px; margin-top: 10px;">Prepárate porque nos vamos de:</p>
            <div class="winner-phrase">{SECRET_PHRASE}</div>
            <p>¡Va a ser increíble!</p>
        </div>
    """, unsafe_allow_html=True)
    
    try:
        st.image(IMAGE_URL, use_container_width=True)
    except:
        pass
        
    st.success("✅ Regalo desbloqueado.")
    
    if st.button("🔄 Jugar otra vez"):
        for key in list(st.session_state.keys()): del st.session_state[key]
        st.rerun()
    st.stop()

# --- INTERFAZ PRINCIPAL ---
st.title("🧩 El Gran Quiz")
st.write("Responde las preguntas antes de que se acabe el tiempo para desbloquear las letras del regalo.")
draw_board()

# FASE DE PREGUNTA
if st.session_state.phase == 'question':
    
    if st.session_state.current_q_index >= len(questions):
        st.info("😅 ¡Se acabaron las preguntas! Ahora te toca adivinar la frase abajo.")
    else:
        show_timer()
        
        current_idx = st.session_state.current_q_index
        q_data = questions[current_idx]
        
        st.markdown(f'<div class="question-box">{q_data["q"]}</div>', unsafe_allow_html=True)
        
        if f"start_q_{current_idx}" not in st.session_state:
            st.session_state[f"start_q_{current_idx}"] = time.time()
        
        cols = st.columns(1) 
        
        for option in q_data["options"]:
            if cols[0].button(option):
                # 1. Comprobar TIEMPO
                # CAMBIO: Damos 62 segundos (60 + 2 de buffer técnico)
                elapsed = time.time() - st.session_state[f"start_q_{current_idx}"]
                
                if elapsed > 62:
                    st.error("⌛ ¡TIEMPO AGOTADO! Has tardado mucho.")
                    st.toast("Pierdes el turno de letras...", icon="🐢")
                    time.sleep(2)
                    st.session_state.current_q_index += 1
                    st.rerun()
                
                elif option == q_data["answer"]:
                    st.session_state.phase = 'reward'
                    st.rerun()
                else:
                    st.error(q_data["error"])

# FASE DE PREMIO
elif st.session_state.phase == 'reward':
    st.success("✅ ¡CORRECTO!")
    st.markdown("<h3 style='text-align: center;'>🎁 ¡Letras desbloqueadas!</h3>", unsafe_allow_html=True)
    
    if st.button("🔓 DESCUBRIR PISTAS Y SIGUIENTE", type="primary"):
        reveal_random_letters()
        st.session_state.current_q_index += 1
        st.session_state.phase = 'question'
        st.rerun()

# --- ZONA PARA RESOLVER ---
st.markdown("<div class='solve-zone'>", unsafe_allow_html=True)
st.write("### 🧠 ¿Sabes ya cuál es el regalo?")
st.write("Escríbelo aquí (¡cuidado con las faltas!):")

col_in, col_bt = st.columns([3, 1])
with col_in:
    guess = st.text_input("Solución:", key="solver", label_visibility="collapsed")
with col_bt:
    if st.button("🚀 PROBAR"):
        guess_clean = guess.upper().strip().replace("Í","I").replace("Á","A").replace("É","E").replace("Ó","O").replace("Ú","U")
        phrase_clean = SECRET_PHRASE.replace("Í","I").replace("Á","A").replace("É","E").replace("Ó","O").replace("Ú","U")
        
        if guess_clean == phrase_clean:
            st.session_state.game_won = True
            st.rerun()
        else:
            st.toast("❌ ¡Nop! Sigue intentando", icon="🚫")
            st.error("Esa no es la frase correcta.")
st.markdown("</div>", unsafe_allow_html=True)
