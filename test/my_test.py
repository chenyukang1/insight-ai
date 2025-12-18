
class Car:
    def __init__(self, model):
        self.model = model
    
    def show_info(self):
        print(f"It's a {self.model} car.")

mycar = Car("Tesla")

mycar.show_info()