def get_error_code(init_value=100000):
    def wrapper():
        nonlocal init_value
        init_value += 1
        return init_value

    return wrapper
