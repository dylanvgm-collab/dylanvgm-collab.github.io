import random

def ataque():
    dano = random.randint(5, 15)
    return dano

vida_jugador = 50
vida_monstruo = 50

while vida_jugador > 0 and vida_monstruo > 0:
    # Turno del jugador
    dano_jugador = ataque()
    vida_monstruo = vida_monstruo - dano_jugador
    print("Atacaste al monstruo y le hiciste", dano_jugador, "de daño. Vida del monstruo:", vida_monstruo)
    
   
    if vida_monstruo > 0:
        dano_monstruo = ataque()
        vida_jugador = vida_jugador - dano_monstruo
        print("El monstruo te atacó y te hizo", dano_monstruo, "de daño. Tu vida:", vida_jugador)
    
    print("-" * 40) # Separador visual entre turnos

# 3. Condicional if
if vida_jugador <= 0:
    print("¡Perdiste la batalla! El monstruo te ha derrotado.")
else:
    print("¡Ganaste! El monstruo perdió la batalla.")
