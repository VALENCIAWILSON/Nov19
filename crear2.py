import random

def jugar():
    print("🎯 Bienvenido al juego de Adivina el Número Secreto")
    print("Estoy pensando en un número del 1 al 10...")
    
    numero_secreto = random.randint(1, 10)
    intentos = 3

    while intentos > 0:
        try:
            adivinanza = int(input(f"\nTe quedan {intentos} intento(s). Ingresa tu número: "))
        except ValueError:
            print("❌ Eso no es un número válido.")
            continue

        if adivinanza == numero_secreto:
            print("🎉 ¡Correcto! ¡Has adivinado el número secreto!")
            break
        elif adivinanza < numero_secreto:
            print("🔼 El número secreto es mayor.")
        else:
            print("🔽 El número secreto es menor.")

        intentos -= 1

    if intentos == 0 and adivinanza != numero_secreto:
        print(f"\n😢 Has perdido. El número secreto era {numero_secreto}.")

if __name__ == "__main__":
    jugar()