from Azul import Azul, AzulExercise

azul = Azul(AzulExercise.Default)


while azul.can_move_forward():
    azul.move_forward()

azul.turn_left()

azul.move_forward()

for x in range(3):
    azul.turn_left()

azul.move_forward()


azul.stop()