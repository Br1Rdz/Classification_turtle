# import os
# import keras 
# from keras.models import load_model
import streamlit as st
import numpy as np
import tensorflow as tf
from PIL import Image 
import tempfile
import base64
import re
import json
import random_responses
import time
import matplotlib.pyplot as plt
import pathlib
from streamlit_extras.app_logo import add_logo
import zipfile
import time


#Decoracion de la app
st.set_page_config(page_title="Imagen Classification", 
                   page_icon=":turtle:", 
                   layout="wide",
                   initial_sidebar_state="auto",
                   menu_items=None)

#-------- Hide streamlit style ------------    
hide_st_style = '''
                    <style>
                    #Main Menu {visibility:hidden;}
                    footer {visibility:hidden;}
                    header {visibility:hidden;}
                    </style>
    '''
st.markdown(hide_st_style, unsafe_allow_html= True)

#https://discuss.streamlit.io/t/how-to-indent-bullet-point-list-items/28594/3
#color backgroun
#https://discuss.streamlit.io/t/how-to-set-the-background-color-and-text-color-of-st-header-st-write-etc-and-let-the-text-be-showed-at-the-left-side-of-input-and-select-box/11826/6
markdown = """
La app realiza clasificacion de imagenes de las siguientes especies:
- *Gopherus flavomarginatus*
- *Kinosternon flavescens*
- *Terrapene coahuila*
- *Trachemys scripta*
\n
El uso del Chatbot se desplega al clasificar tu imagen
- Algunos ejemplos de pregunta:
- Descripcion de *Gopherus flavomarginatus*
- Distribucion de *Trachemys scripta*
\n
:grey-background[*Developed  by Bruno Rodriguez*]
"""
st.sidebar.title("INFORMACION\nV.1.0")
st.sidebar.info(markdown)

logo = "./LOGO.png"
st.sidebar.image(logo)


#st.title("Ask my JORGE")
st.markdown("<h1 style='text-align: center;'>Ask my JORGE</h1>", unsafe_allow_html=True)

#st.markdown("<h1 style='text-align: center; color: red;'>Ask my JORGE</h1>", unsafe_allow_html=True)

# #funcion para cargar los css
# def load_css(file_path):
#     with open(file_path) as f:
#         st.html(f"<style>{f.read()}</style>")

# css_path = pathlib.Path("./assets/styles.css")
# load_css(css_path)        

#Script main chatbot
def load_json(file):
    with open(file) as bot_responses:
        # print(f"Loaded '{file}' succesfully!")
        return json.load(bot_responses)

responses_data = load_json("./bot.json")

def modify_output(input):
    # Iterate over each word in the input string
    for text in input.split(" "):
        # Yield the word with an added space
        yield text + " "
        # Introduce a small delay between each word
        time.sleep(0.05)
  

def get_responses(input_string):
    split_message = re.split(r'\s+|[,;?!.-]\s*', input_string.lower())
    score_list = []
    
    for response in responses_data:
        response_score = 0
        required_score = 0
        required_words = response["required_words"]
        
        if required_words:
            for word in split_message:
                if word in required_words:
                    required_score += 1
        
        if response_score == len(required_words):
            for word in split_message:
                if word in response["user_input"]:
                    response_score += 1 
        
        score_list.append(response_score)
        
        
    best_response = max(score_list)
    response_index = score_list.index(best_response)
        
    if input_string == "":
        return "Que quieres saber sobre las tortugas :)"
        
    if best_response != 0:
        return responses_data[response_index]["bot_response"]
        
    return random_responses.random_string()
########

#Tensorflow completo

##Clasificacion de imagen
#nombres de las tortugas
turtle_name = ['Gopherus flavomarginatus', 'Kinisternon flavescens',
               'Terrapene coahuila', 'Trachemys scripta']

#carga del modelo
model = tf.keras.models.load_model('./turtle_model_V_1_7.keras')

#######################################
#def classify_images(image_path):
#     input_image = tf.keras.utils.load_img(image_path, target_size= (250, 250))
#     input_image_array = tf.keras.utils.img_to_array(input_image)
#     input_image_exp_dim = tf.expand_dims(input_image_array, 0)

#     prediction = model.predict(input_image_exp_dim)
#     result = tf.nn.softmax(prediction[0])
#     #https://stackoverflow.com/questions/45310254/fixed-digits-after-decimal-with-f-strings
#     outcome = f"The imagen belog to {turtle_name[np.argmax(result)]} with score {max(result) * 100:.3f}"
#     return outcome
###########################################

def classify_images(image_path):
      input_image = tf.keras.utils.load_img(image_path, target_size= (224, 224))
      input_image_array = tf.keras.utils.img_to_array(input_image)
      input_image_exp_dim = tf.expand_dims(input_image_array, 0)

      prediction = model.predict(input_image_exp_dim)
      result = tf.nn.softmax(prediction[0])
# #     # #https://stackoverflow.com/questions/45310254/fixed-digits-after-decimal-with-f-strings
#      # outcome = f"The imagen belog to {turtle_name[np.argmax(result)]} with score {max(result) * 100:.3f}"
      outcome = f'Tu imagen es clasificada como: {turtle_name[np.argmax(result)]}'


# #     #Grafico de la distribucion de probabilidades
      class_turtle = ['Gopherus flavomarginatus',
                      'Kinosternon flavescens', 
                      'Terrapene coahuila', 
                      'Trachemys scripta']
     
     
      fig, ax = plt.subplots(figsize=(3, 3))
      y_pos = np.arange(len(class_turtle))
      ax.barh(y_pos, prediction[0], align = 'center')
      ax.set_yticks(y_pos)
      ax.set_yticklabels(class_turtle)
      ax.invert_yaxis()
      ax.set_xlabel("Probality")
      ax.set_title("Turtle Classification")

#     # Mostrar la imagen y el resultado en Streamlit
#      #st.image(input_image, caption='Uploaded Image', use_column_width=True)
#      #st.write(outcome)
      st.pyplot(fig)
         
      return outcome
# ################################

# Cargar el modelo TFLite

# interpreter = tf.lite.Interpreter(model_path='./turtle_model_V_1_7.tflite')
# interpreter.allocate_tensors()

# # Obtener detalles de entrada y salida
# input_details = interpreter.get_input_details()
# output_details = interpreter.get_output_details()

# Lista de nombres de tortugas
# class_turtle = ['Gopherus flavomarginatus', 'Kinosternon flavescens', 'Terrapene coahuila', 'Trachemys scripta']

# def classify_images(image_path):
#     # Preprocesar la imagen
#     input_image = tf.keras.utils.load_img(image_path, target_size=(224, 224))
#     input_image_array = tf.keras.utils.img_to_array(input_image)
#     input_image_exp_dim = tf.expand_dims(input_image_array, 0)

#     # Convert the EagerTensor to a NumPy array and then change the data type
#     input_image_exp_dim = tf.cast(input_image_exp_dim, dtype=tf.float32)
#     #input_image_exp_dim = input_image_exp_dim.astype(np.float32)  # Asegúrate de que sea float32 para TFLite

#     # Hacer predicción con el intérprete TFLite
#     interpreter.set_tensor(input_details[0]['index'], input_image_exp_dim)
#     interpreter.invoke()
#     prediction = interpreter.get_tensor(output_details[0]['index'])[0]

#     # Aplicar softmax para obtener probabilidades
#     result = tf.nn.softmax(prediction)
#     outcome = f"The image belongs to {class_turtle[np.argmax(result)]} with a score of {max(result) * 100:.3f}%"

#     # Crear gráfico de la distribución de probabilidades
#     fig, ax = plt.subplots()
#     y_pos = np.arange(len(class_turtle))
#     ax.barh(y_pos, result, align='center')
#     ax.set_yticks(y_pos)
#     ax.set_yticklabels(class_turtle)
#     ax.invert_yaxis()
#     ax.set_xlabel("Probability")
#     ax.set_title("Turtle Classification")

#     # Imprimir el resultado
#     #print(outcome)
#     st.pyplot(fig)
#     # Mostrar el gráfico
#     return outcome

#Carga de la imagen a clasificar
file = st.file_uploader("Porfavor carga una imagen", type = ["jpg","png"])

if file is not None:
    # Create a temporary file to save the uploaded image
    with tempfile.NamedTemporaryFile(delete=False) as temp_file:
        temp_file.write(file.getbuffer())
        temp_file_path = temp_file.name
    
    image = Image.open(temp_file_path)
    st.image(image, width=200)

    # Classify the image using the temporary file path
    classification_result = classify_images(temp_file_path)
    st.markdown(classification_result)

    st.markdown("""
    <style>
        audio {
            display: none;
        }
    </style>
    """, unsafe_allow_html=True)

    st.audio("./Finish.mp3", autoplay=True)

#auto play de cancion    
#https://discuss.streamlit.io/t/how-to-play-an-audio-file-automatically-generated-using-text-to-speech-in-streamlit/33201/2   
    # def autoplay_audio(file_path: str):
    #     with open(file_path, "rb") as f:
    #         data = f.read()
    #         b64 = base64.b64encode(data).decode()
    #         md = f"""
    #              <audio controls autoplay="true">
    #              <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
    #              </audio>
    #              """
    #         st.markdown(
    #               md,
    #              unsafe_allow_html=True,
    #         )

    # #st.write("# Auto-playing Audio!")
    
    # autoplay_audio("./Finish.mp3") 
    
#chatbot interface   
# Interfaz de Streamlit
    st.markdown('''### Chatbot de Tortugas 🐢 ''')
    # st.markdown('''Ejemplo: 
    #                 \n- Descripcion de *Gopherus flavomarginatus*
    #                 \n- Distribucion de *Trachemys scripta*
    #             ''')
   # https://stackoverflow.com/questions/78966048/how-to-change-background-color-of-st-text-input-in-streamlit
    st.markdown("""
    <style>
        .stTextInput input[aria-label="Tú:"] {
            background-color: #1db2cc;
            color: #000000;
        }
    </style>
    """, unsafe_allow_html=True)

    # Caja de texto para entrada del usuario
    # user_input = st.text_input("Tú:", "")

    # Mostrar la respuesta del bot
    # if user_input:

    if 'messages' not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message['role']):
            st.markdown(message['content'])

    if prompt := st.chat_input('¿Cuál es tu pregunta sobre las tortugas?'):
    #La pregunta que formulaste se quedara mostrada
        with st.chat_message('user', avatar="./Clicker.jpg"):
            st.markdown(prompt)
    
        st.session_state.messages.append({'role':'user','content':prompt}) 

        with st.spinner('Dejame pensar la respuesta...'): #Para crear un spinnner   
            bot_response = get_responses(prompt)
            
        # st.text_area("BugNo:", modify_output(bot_response), height=10, max_chars=None)
        with st.chat_message('Momos', avatar="🤖"):
            st.write_stream(modify_output(bot_response))

        st.session_state.messages.append({'role':'Momos','content':bot_response})       
    
# else:
#     #st.text("No has cargado imagen aún!")
#     st.text("")

# #chatbot interface   
# # Interfaz de Streamlit
# st.markdown('''### Chatbot de Tortugas 🐢 ''')
# st.write("Ejemplo: Distribucion de *Trachemys scripta*")

# # Caja de texto para entrada del usuario
# user_input = st.text_input("Tú:", "")

# # Mostrar la respuesta del bot
# if user_input:
#     bot_response = get_responses(user_input)
#     st.text_area("BugNo:", bot_response, height=10, max_chars=None)
