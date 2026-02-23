import random

class AzulUtility:
    @staticmethod
    def get_random_number(min_val=0, max_val=0):
        return random.randint(int(min_val), int(max_val))