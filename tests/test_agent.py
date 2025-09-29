from agent.handle_user_message import handle_user_message

mensajes = [
    "hola",
    "recomendame ropa para la primavera",
    "recomendame algo ligero para el verano",
    "recomendame un oufit para una cena formal",
]

for msg in mensajes:
    respuesta = handle_user_message(msg)
    print(f"Usuario: {msg}")
    print(f"Agente: {respuesta}\n{'-'*50}")